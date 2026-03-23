'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { api } from '@/lib/api';
import { Ticket as TicketIcon, Plus, Loader2, X } from 'lucide-react';
import type { TicketStatus, Priority } from '@/components/ui/badge';

interface Ticket {
  id: string;
  subject: string;
  summary: string | null;
  status: TicketStatus;
  priority: Priority;
  assigned_agent_id: string | null;
  customer_id: string | null;
  conversation_id: string | null;
  tags: string[];
  created_at: string;
  updated_at: string;
}

interface TicketsResponse {
  data: {
    items: Ticket[];
    total: number;
    page: number;
    page_size: number;
  };
}

function relativeTime(dateStr: string): string {
  const now = Date.now();
  const then = new Date(dateStr).getTime();
  const diffSec = Math.floor((now - then) / 1000);

  if (diffSec < 60) return 'just now';
  const diffMin = Math.floor(diffSec / 60);
  if (diffMin < 60) return `${diffMin}m ago`;
  const diffHr = Math.floor(diffMin / 60);
  if (diffHr < 24) return `${diffHr}h ago`;
  const diffDay = Math.floor(diffHr / 24);
  if (diffDay < 30) return `${diffDay}d ago`;
  const diffMon = Math.floor(diffDay / 30);
  return `${diffMon}mo ago`;
}

export default function TicketsPage() {
  const router = useRouter();
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  // Form state
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<Priority>('medium');

  const fetchTickets = useCallback(async () => {
    try {
      setError(null);
      const res = await api.get<TicketsResponse>('/tickets');
      setTickets(res.data.items);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to load tickets';
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTickets();
  }, [fetchTickets]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!subject.trim()) return;

    setSubmitting(true);
    try {
      await api.post('/tickets', {
        subject: subject.trim(),
        description: description.trim(),
        priority,
        tags: [],
      });
      setSubject('');
      setDescription('');
      setPriority('medium');
      setShowForm(false);
      setLoading(true);
      await fetchTickets();
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to create ticket';
      setError(message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <PageHeader
        title="My Tickets"
        description="Track the status of your support requests"
        action={
          <Button size="sm" onClick={() => setShowForm((v) => !v)}>
            {showForm ? (
              <>
                <X size={16} className="mr-1.5" />
                Cancel
              </>
            ) : (
              <>
                <Plus size={16} className="mr-1.5" />
                New Ticket
              </>
            )}
          </Button>
        }
      />

      {/* Inline create form */}
      {showForm && (
        <Card className="mt-4">
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              id="subject"
              label="Subject"
              placeholder="Brief summary of your issue"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              required
            />

            <div className="flex flex-col gap-1.5">
              <label
                htmlFor="description"
                className="block text-sm font-medium text-text-primary"
              >
                Description
              </label>
              <textarea
                id="description"
                rows={4}
                placeholder="Describe your issue in detail..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full rounded-md border border-input-border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 resize-none"
              />
            </div>

            <div className="flex flex-col gap-1.5">
              <label
                htmlFor="priority"
                className="block text-sm font-medium text-text-primary"
              >
                Priority
              </label>
              <select
                id="priority"
                value={priority}
                onChange={(e) => setPriority(e.target.value as Priority)}
                className="h-10 w-full rounded-md border border-input-border bg-surface px-3 text-sm text-text-primary focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>

            <div className="flex justify-end">
              <Button type="submit" size="sm" disabled={submitting || !subject.trim()}>
                {submitting ? (
                  <>
                    <Loader2 size={14} className="mr-1.5 animate-spin" />
                    Creating...
                  </>
                ) : (
                  'Create Ticket'
                )}
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Error state */}
      {error && (
        <div className="mt-4 rounded-lg border border-error/20 bg-error/5 px-4 py-3 text-sm text-error">
          {error}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="mt-8 flex justify-center">
          <Loader2 size={24} className="animate-spin text-brand" />
        </div>
      )}

      {/* Empty state */}
      {!loading && !error && tickets.length === 0 && (
        <Card className="mt-4">
          <div className="py-16 flex flex-col items-center justify-center text-center">
            <TicketIcon className="text-text-muted mb-3" size={40} strokeWidth={1.5} />
            <p className="text-sm font-medium text-text-primary">No tickets yet</p>
            <p className="text-sm text-text-muted mt-1">
              Your support tickets will appear here
            </p>
            <Button
              variant="secondary"
              size="sm"
              className="mt-4"
              onClick={() => setShowForm(true)}
            >
              Create your first ticket
            </Button>
          </div>
        </Card>
      )}

      {/* Ticket list */}
      {!loading && tickets.length > 0 && (
        <div className="mt-4 space-y-2">
          {tickets.map((ticket) => (
            <button
              key={ticket.id}
              type="button"
              onClick={() => router.push(`/tickets/${ticket.id}`)}
              className="w-full text-left bg-surface border border-border rounded-lg px-4 py-3 hover:border-brand/30 transition-colors duration-150 cursor-pointer"
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium text-text-primary truncate">
                    {ticket.subject}
                  </p>
                  <div className="mt-1.5 flex items-center gap-2 flex-wrap">
                    <Badge status={ticket.status} />
                    <Badge priority={ticket.priority} />
                    {ticket.tags.map((tag) => (
                      <span
                        key={tag}
                        className="inline-flex items-center rounded-full bg-bg px-2 py-0.5 text-xs text-text-muted"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
                <span className="text-xs text-text-muted whitespace-nowrap flex-shrink-0">
                  {relativeTime(ticket.created_at)}
                </span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
