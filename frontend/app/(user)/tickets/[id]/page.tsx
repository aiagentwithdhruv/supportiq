'use client';

import { useEffect, useState, use } from 'react';
import Link from 'next/link';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { api } from '@/lib/api';
import { ArrowLeft, Loader2 } from 'lucide-react';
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

interface TicketResponse {
  data: Ticket;
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

interface TicketDetailPageProps {
  params: Promise<{ id: string }>;
}

export default function TicketDetailPage({ params }: TicketDetailPageProps) {
  const { id } = use(params);
  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchTicket() {
      try {
        const res = await api.get<TicketResponse>(`/tickets/${id}`);
        setTicket(res.data);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : 'Failed to load ticket';
        setError(message);
      } finally {
        setLoading(false);
      }
    }
    fetchTicket();
  }, [id]);

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto pt-16 flex justify-center">
        <Loader2 size={24} className="animate-spin text-brand" />
      </div>
    );
  }

  if (error || !ticket) {
    return (
      <div className="max-w-3xl mx-auto">
        <div className="mb-4">
          <Link
            href="/tickets"
            className="inline-flex items-center gap-1.5 text-sm text-text-muted hover:text-text-primary transition-colors"
          >
            <ArrowLeft size={14} />
            Back to tickets
          </Link>
        </div>
        <div className="rounded-lg border border-error/20 bg-error/5 px-4 py-3 text-sm text-error">
          {error ?? 'Ticket not found'}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-4">
        <Link
          href="/tickets"
          className="inline-flex items-center gap-1.5 text-sm text-text-muted hover:text-text-primary transition-colors"
        >
          <ArrowLeft size={14} />
          Back to tickets
        </Link>
      </div>

      <PageHeader title={ticket.subject} />

      <div className="mt-4 space-y-4">
        {/* Ticket meta */}
        <Card title="Details">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-text-muted">Status</p>
              <Badge status={ticket.status} className="mt-1" />
            </div>
            <div>
              <p className="text-text-muted">Priority</p>
              <Badge priority={ticket.priority} className="mt-1" />
            </div>
            <div>
              <p className="text-text-muted">Created</p>
              <p className="text-text-primary font-medium mt-1">
                {formatDate(ticket.created_at)}
              </p>
            </div>
            <div>
              <p className="text-text-muted">Last updated</p>
              <p className="text-text-primary font-medium mt-1">
                {formatDate(ticket.updated_at)}
              </p>
            </div>
            <div>
              <p className="text-text-muted">Assigned to</p>
              <p className="text-text-primary font-medium mt-1">
                {ticket.assigned_agent_id ?? 'Unassigned'}
              </p>
            </div>
            <div>
              <p className="text-text-muted">Tags</p>
              <div className="mt-1 flex flex-wrap gap-1">
                {ticket.tags.length > 0 ? (
                  ticket.tags.map((tag) => (
                    <span
                      key={tag}
                      className="inline-flex items-center rounded-full bg-bg px-2 py-0.5 text-xs text-text-muted"
                    >
                      {tag}
                    </span>
                  ))
                ) : (
                  <p className="text-text-muted font-medium">None</p>
                )}
              </div>
            </div>
          </div>
        </Card>

        {/* Description */}
        {ticket.summary && (
          <Card title="Description">
            <p className="text-sm text-text-primary whitespace-pre-wrap leading-relaxed">
              {ticket.summary}
            </p>
          </Card>
        )}
      </div>
    </div>
  );
}
