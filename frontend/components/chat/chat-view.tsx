'use client';

import { useEffect, useRef, useState } from 'react';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { MessageSquare, Send, Loader2 } from 'lucide-react';
import { authService } from '@/services/auth';
import { api } from '@/lib/api';

interface ChatMessage {
  id: string;
  content: string;
  sender_type: 'customer' | 'ai';
  created_at: string;
  sources?: Array<{ chunk_id: string; content_preview: string; similarity: number }>;
}

function getWsBase() {
  if (process.env.NEXT_PUBLIC_WS_URL) return process.env.NEXT_PUBLIC_WS_URL;
  if (typeof window === 'undefined') return 'ws://localhost:8000/api/v1';
  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${proto}//${window.location.host}/api/v1`;
}
const WS_BASE = getWsBase();

export function ChatView() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Create conversation + connect WebSocket on mount
  useEffect(() => {
    let aborted = false;
    let ws: WebSocket | null = null;

    async function init() {
      const user = authService.getUser();
      const tenantId = user?.tenant_id;
      if (!tenantId) return;

      try {
        // Create conversation
        const res = await api.post<{ data: { id: string } }>(
          '/chat/conversations',
          { tenant_id: tenantId, customer_id: user?.id }
        );

        // If React strict mode unmounted us during the await, bail out
        if (aborted) return;

        const convId = res.data.id;
        setConversationId(convId);

        // Connect WebSocket with auth token
        const token = authService.getToken() || '';
        ws = new WebSocket(`${WS_BASE}/chat/ws/${convId}?token=${encodeURIComponent(token)}`);
        wsRef.current = ws;

        ws.onopen = () => {
          if (!aborted) setIsConnected(true);
        };
        ws.onclose = () => {
          if (!aborted) setIsConnected(false);
        };
        ws.onerror = () => {
          if (!aborted) setIsConnected(false);
        };

        ws.onmessage = (event) => {
          if (aborted) return;
          const data = JSON.parse(event.data) as ChatMessage;
          setMessages((prev) => [...prev, data]);
          setIsLoading(false);
        };
      } catch (err) {
        if (!aborted) console.error('Failed to init chat:', err);
      }
    }

    init();

    return () => {
      aborted = true;
      ws?.close();
      wsRef.current = null;
    };
  }, []);

  function handleSend() {
    const content = input.trim();
    if (!content || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;

    const user = authService.getUser();

    // Add user message to UI
    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      content,
      sender_type: 'customer',
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    // Send via WebSocket
    wsRef.current.send(JSON.stringify({
      content,
      tenant_id: user?.tenant_id ?? '',
    }));

    inputRef.current?.focus();
  }

  function handleKeyDown(e: React.KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  function formatTime(iso: string) {
    return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  return (
    <div className="max-w-3xl mx-auto h-full flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <PageHeader title="Chat" description="Get instant AI-powered support" />
        <div className="flex items-center gap-2 text-xs text-text-muted">
          <span
            className={`w-2 h-2 rounded-full ${isConnected ? 'bg-success' : 'bg-error'}`}
          />
          {isConnected ? 'Connected' : 'Disconnected'}
        </div>
      </div>

      <Card className="flex-1 min-h-96 flex flex-col">
        {/* Messages list */}
        <div className="flex-1 p-4 overflow-y-auto space-y-4">
          {messages.length === 0 ? (
            <div className="h-full flex items-center justify-center">
              <div className="text-center">
                <MessageSquare className="mx-auto mb-3 text-text-muted" size={40} strokeWidth={1.5} />
                <p className="text-sm font-medium text-text-primary">No messages yet</p>
                <p className="text-sm text-text-muted mt-1">Start a conversation to get help</p>
              </div>
            </div>
          ) : (
            messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.sender_type === 'customer' ? 'justify-end' : 'justify-start'}`}
              >
                <div className="max-w-[80%]">
                  <div
                    className={
                      msg.sender_type === 'customer'
                        ? 'bg-brand text-white rounded-2xl rounded-br-sm px-4 py-2'
                        : 'bg-gray-100 text-text-primary rounded-2xl rounded-bl-sm px-4 py-2'
                    }
                  >
                    <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                  </div>
                  {/* Sources */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1">
                      {msg.sources.map((src, i) => (
                        <span
                          key={i}
                          className="inline-block text-[10px] px-2 py-0.5 rounded-full bg-brand/10 text-brand"
                          title={src.content_preview}
                        >
                          Source {i + 1} ({Math.round(src.similarity * 100)}%)
                        </span>
                      ))}
                    </div>
                  )}
                  <p className={`text-xs mt-1 ${msg.sender_type === 'customer' ? 'text-right' : ''} text-text-muted`}>
                    {formatTime(msg.created_at)}
                  </p>
                </div>
              </div>
            ))
          )}

          {/* Typing indicator */}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 rounded-2xl rounded-bl-sm px-4 py-3">
                <div className="flex gap-1">
                  <span className="w-2 h-2 rounded-full bg-text-muted animate-bounce [animation-delay:0ms]" />
                  <span className="w-2 h-2 rounded-full bg-text-muted animate-bounce [animation-delay:150ms]" />
                  <span className="w-2 h-2 rounded-full bg-text-muted animate-bounce [animation-delay:300ms]" />
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input area */}
        <div className="border-t border-border p-4">
          <div className="flex items-center gap-3">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Type your message..."
              disabled={isLoading || !isConnected}
              className="flex-1 h-10 rounded-md border border-input-border bg-surface px-3 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 disabled:opacity-50"
            />
            <Button
              size="sm"
              onClick={handleSend}
              disabled={isLoading || !input.trim() || !isConnected}
            >
              {isLoading ? (
                <Loader2 size={16} className="animate-spin" />
              ) : (
                <>
                  <Send size={16} className="mr-1.5" />
                  Send
                </>
              )}
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
}
