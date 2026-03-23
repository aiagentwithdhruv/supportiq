'use client';

import { useEffect, useState } from 'react';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import {
  Ticket,
  MessageSquare,
  Users,
  BookOpen,
  FileText,
  Layers,
  User,
  Mail,
  AlertCircle,
} from 'lucide-react';
import { api } from '@/lib/api';

// ---------------------------------------------------------------------------
// Types — aligned with backend /analytics/dashboard response
// ---------------------------------------------------------------------------

interface DashboardData {
  tickets: {
    total: number;
    open: number;
    pending: number;
    resolved: number;
    closed: number;
  };
  conversations: {
    total: number;
    active: number;
  };
  knowledge_base: {
    total_documents: number;
    total_chunks: number;
  };
  team: {
    total_agents: number;
    total_customers: number;
  };
  messages: {
    total: number;
  };
  period: string;
}

interface TicketRow {
  id: string;
  title: string;
  status: string;
  priority: string;
  customer_id?: string;
  customer_name?: string;
  created_at: string;
}

interface AgentRow {
  id: string;
  user_id: string;
  display_name?: string;
  full_name?: string;
  name?: string;
  email?: string;
  status?: string;
  is_active?: boolean;
}

interface MetricCard {
  label: string;
  value: string;
  subtitle: string;
  icon: React.ElementType;
  iconBg: string;
  iconColor: string;
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const STATUS_STYLES: Record<string, string> = {
  open: 'bg-brand/10 text-brand',
  pending: 'bg-warning/10 text-warning',
  resolved: 'bg-success/10 text-success',
  closed: 'bg-gray-100 text-text-muted',
};

function timeAgo(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60_000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

function initials(name: string): string {
  return name
    .split(' ')
    .map((w) => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}

const AVATAR_COLORS = ['bg-brand', 'bg-success', 'bg-warning', 'bg-error', 'bg-brand/70'];

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [tickets, setTickets] = useState<TicketRow[]>([]);
  const [agents, setAgents] = useState<AgentRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [dashRes, ticketsRes, agentsRes] = await Promise.allSettled([
          api.get<{ data: DashboardData }>('/analytics/dashboard'),
          api.get<{ items: TicketRow[] } | TicketRow[]>('/tickets?page_size=5'),
          api.get<{ items: AgentRow[] } | AgentRow[]>('/admin/agents'),
        ]);

        if (dashRes.status === 'fulfilled') {
          setData(dashRes.value.data);
        } else {
          setError('Failed to load dashboard analytics.');
        }

        if (ticketsRes.status === 'fulfilled') {
          const raw = ticketsRes.value;
          setTickets(Array.isArray(raw) ? raw : (raw as { items: TicketRow[] }).items ?? []);
        }

        if (agentsRes.status === 'fulfilled') {
          const raw = agentsRes.value;
          setAgents(Array.isArray(raw) ? raw : (raw as { items: AgentRow[] }).items ?? []);
        }
      } catch {
        setError('Failed to load dashboard data.');
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  // Build metric cards from real data
  const metrics: MetricCard[] = data
    ? [
        {
          label: 'OPEN TICKETS',
          value: String(data.tickets.open),
          subtitle: `${data.tickets.total} total tickets`,
          icon: Ticket,
          iconBg: 'bg-brand/10',
          iconColor: 'text-brand',
        },
        {
          label: 'CONVERSATIONS',
          value: String(data.conversations.total),
          subtitle: `${data.conversations.active} active now`,
          icon: MessageSquare,
          iconBg: 'bg-success/10',
          iconColor: 'text-success',
        },
        {
          label: 'AGENTS',
          value: String(data.team.total_agents),
          subtitle: `${data.team.total_customers} customers`,
          icon: Users,
          iconBg: 'bg-warning/10',
          iconColor: 'text-warning',
        },
        {
          label: 'KB DOCUMENTS',
          value: String(data.knowledge_base.total_documents),
          subtitle: `${data.knowledge_base.total_chunks.toLocaleString()} chunks indexed`,
          icon: BookOpen,
          iconBg: 'bg-brand/10',
          iconColor: 'text-brand',
        },
      ]
    : [];

  // Loading state
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand" />
      </div>
    );
  }

  // Error state (full failure)
  if (error && !data) {
    return (
      <div>
        <PageHeader title="Dashboard" description="Overview of your support operations" />
        <div className="mt-6 flex flex-col items-center justify-center h-48 text-center">
          <AlertCircle size={32} className="text-error mb-2" />
          <p className="text-sm text-text-muted">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div>
      <PageHeader title="Dashboard" description="Overview of your support operations" />

      {/* Metric cards */}
      <div className="mt-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((metric) => {
          const Icon = metric.icon;
          return (
            <Card key={metric.label}>
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-[11px] font-semibold tracking-wider text-text-muted uppercase">
                    {metric.label}
                  </p>
                  <p className="text-3xl font-bold text-text-primary mt-1">{metric.value}</p>
                  <p className="text-xs text-text-muted mt-0.5">{metric.subtitle}</p>
                </div>
                <div
                  className={`w-10 h-10 rounded-lg ${metric.iconBg} flex items-center justify-center flex-shrink-0`}
                >
                  <Icon size={20} className={metric.iconColor} />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Recent Tickets + Agents */}
      <div className="mt-6 grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Recent Tickets */}
        <Card className="lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-text-primary">Recent Tickets</h3>
            <span className="text-xs font-medium text-brand bg-brand/10 px-2 py-0.5 rounded-full">
              {data?.tickets.open ?? 0} open
            </span>
          </div>
          {tickets.length === 0 ? (
            <p className="text-sm text-text-muted py-6 text-center">No tickets yet.</p>
          ) : (
            <div className="space-y-0 divide-y divide-border">
              {tickets.map((ticket) => (
                <div
                  key={ticket.id}
                  className="flex items-center justify-between py-3 first:pt-0 last:pb-0"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div
                      className={`w-2 h-2 rounded-full flex-shrink-0 ${
                        ticket.priority === 'high' || ticket.priority === 'urgent'
                          ? 'bg-error'
                          : ticket.priority === 'medium'
                            ? 'bg-warning'
                            : 'bg-text-muted'
                      }`}
                    />
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-text-primary truncate">
                        {ticket.title}
                      </p>
                      <p className="text-xs text-text-muted">
                        {ticket.customer_name ?? 'Unassigned'} &middot; {timeAgo(ticket.created_at)}
                      </p>
                    </div>
                  </div>
                  <span
                    className={`text-[11px] font-medium px-2.5 py-0.5 rounded-full flex-shrink-0 ${
                      STATUS_STYLES[ticket.status] ?? STATUS_STYLES.open
                    }`}
                  >
                    {ticket.status.replace('_', ' ')}
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Agents */}
        <Card>
          <h3 className="text-base font-semibold text-text-primary mb-4">Support Agents</h3>
          {agents.length === 0 ? (
            <p className="text-sm text-text-muted py-6 text-center">No agents found.</p>
          ) : (
            <div className="space-y-4">
              {agents.map((agent, idx) => {
                const name = agent.display_name || agent.full_name || agent.name || agent.email || 'Agent';
                return (
                  <div key={agent.id} className="flex items-center gap-3">
                    <div
                      className={`w-8 h-8 rounded-full ${AVATAR_COLORS[idx % AVATAR_COLORS.length]} flex items-center justify-center flex-shrink-0`}
                    >
                      <span className="text-white text-xs font-semibold">{initials(name)}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-text-primary">{name}</p>
                      <p className="text-xs text-text-muted">
                        {agent.status ?? (agent.is_active ? 'active' : 'offline')}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </Card>
      </div>

      {/* Bottom row: KB Stats + Team Stats + Messages Stats */}
      {data && (
        <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
                <FileText size={16} className="text-brand" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">Knowledge Base</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Documents</span>
                <span className="font-medium text-text-primary">
                  {data.knowledge_base.total_documents}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Indexed chunks</span>
                <span className="font-medium text-text-primary">
                  {data.knowledge_base.total_chunks.toLocaleString()}
                </span>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-success/10 flex items-center justify-center">
                <User size={16} className="text-success" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">Team</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Agents</span>
                <span className="font-medium text-text-primary">{data.team.total_agents}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Customers</span>
                <span className="font-medium text-text-primary">{data.team.total_customers}</span>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-warning/10 flex items-center justify-center">
                <Mail size={16} className="text-warning" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">Messages</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Total messages</span>
                <span className="font-medium text-text-primary">
                  {data.messages.total.toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Ticket breakdown</span>
                <span className="font-medium text-text-primary">
                  {data.tickets.resolved + data.tickets.closed} resolved &middot;{' '}
                  {data.tickets.pending} in progress
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Period</span>
                <span className="font-medium text-text-primary">
                  {data.period.replace('_', ' ')}
                </span>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
