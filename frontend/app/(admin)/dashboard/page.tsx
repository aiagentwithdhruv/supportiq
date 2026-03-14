'use client';

import { useEffect, useState } from 'react';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import {
  Ticket,
  MessageSquare,
  Clock,
  Bot,
  TrendingUp,
  TrendingDown,
  AlertCircle,
  User,
} from 'lucide-react';
import { api } from '@/lib/api';

interface DashboardData {
  tickets: {
    total: number;
    open: number;
    in_progress: number;
    resolved: number;
    closed: number;
  };
  conversations: {
    total: number;
    active: number;
    ai_resolved: number;
    human_resolved: number;
  };
  performance: {
    avg_resolution_time_minutes: number;
    avg_first_response_time_seconds: number;
    ai_resolution_rate: number;
    customer_satisfaction_score: number;
  };
  ai_usage: {
    total_completions: number;
    total_tokens: number;
    estimated_cost_usd: number;
    avg_confidence: number;
  };
  knowledge_base: {
    total_documents: number;
    total_chunks: number;
    avg_retrieval_score: number;
  };
}

interface MetricCard {
  label: string;
  value: string;
  subtitle: string;
  trend: 'up' | 'down' | 'neutral';
  trendLabel: string;
  icon: React.ElementType;
  iconBg: string;
  iconColor: string;
}

// Mock recent tickets for display
const RECENT_TICKETS = [
  { id: 1, title: 'Unable to access dashboard', customer: 'Sarah Chen', time: '12m ago', status: 'open', priority: 'high' },
  { id: 2, title: 'Billing discrepancy', customer: 'Unassigned', time: '1h ago', status: 'pending', priority: 'medium' },
  { id: 3, title: 'API rate limit questions', customer: 'James Kim', time: '2h ago', status: 'open', priority: 'low' },
  { id: 4, title: 'Export feature not working', customer: 'Sarah Chen', time: '3h ago', status: 'resolved', priority: 'medium' },
  { id: 5, title: 'Password reset not received', customer: 'Maria Garcia', time: '4h ago', status: 'open', priority: 'high' },
];

const TOP_AGENTS = [
  { rank: 1, name: 'Sarah Chen', initials: 'SC', resolved: 34, csat: 4.8, color: 'bg-brand' },
  { rank: 2, name: 'James Kim', initials: 'JK', resolved: 28, csat: 4.6, color: 'bg-success' },
  { rank: 3, name: 'Maria Garcia', initials: 'MG', resolved: 22, csat: 4.9, color: 'bg-warning' },
];

const STATUS_STYLES: Record<string, string> = {
  open: 'bg-brand/10 text-brand',
  pending: 'bg-warning/10 text-warning',
  resolved: 'bg-success/10 text-success',
  closed: 'bg-gray-100 text-text-muted',
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<{ data: DashboardData }>('/analytics/dashboard')
      .then((res) => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const metrics: MetricCard[] = data
    ? [
        {
          label: 'OPEN TICKETS',
          value: String(data.tickets.open),
          subtitle: `${Math.round((data.tickets.open / Math.max(data.tickets.total, 1)) * 100)}% of total`,
          trend: 'up',
          trendLabel: '+12% vs last week',
          icon: Ticket,
          iconBg: 'bg-brand/10',
          iconColor: 'text-brand',
        },
        {
          label: 'ACTIVE CONVERSATIONS',
          value: String(data.conversations.total),
          subtitle: `${data.conversations.active} live now`,
          trend: 'up',
          trendLabel: '+8% vs last week',
          icon: MessageSquare,
          iconBg: 'bg-success/10',
          iconColor: 'text-success',
        },
        {
          label: 'AVG RESOLUTION TIME',
          value: `${(data.performance.avg_resolution_time_minutes / 60).toFixed(1)}h`,
          subtitle: `Down from ${((data.performance.avg_resolution_time_minutes + 42) / 60).toFixed(1)}h`,
          trend: 'down',
          trendLabel: '-18% vs last week',
          icon: Clock,
          iconBg: 'bg-warning/10',
          iconColor: 'text-warning',
        },
        {
          label: 'AI RESOLUTION RATE',
          value: `${Math.round(data.performance.ai_resolution_rate * 100)}%`,
          subtitle: 'Across all channels',
          trend: 'up',
          trendLabel: '+5% vs last week',
          icon: Bot,
          iconBg: 'bg-brand/10',
          iconColor: 'text-brand',
        },
      ]
    : [];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand" />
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
                  <div className="flex items-center gap-1 mt-2">
                    {metric.trend === 'up' ? (
                      <TrendingUp size={12} className="text-success" />
                    ) : (
                      <TrendingDown size={12} className="text-success" />
                    )}
                    <span className="text-xs text-success">{metric.trendLabel}</span>
                  </div>
                </div>
                <div className={`w-10 h-10 rounded-lg ${metric.iconBg} flex items-center justify-center flex-shrink-0`}>
                  <Icon size={20} className={metric.iconColor} />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Recent Tickets + Top Agents */}
      <div className="mt-6 grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Recent Tickets */}
        <Card className="lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-text-primary">Recent Tickets</h3>
            <span className="text-xs font-medium text-brand bg-brand/10 px-2 py-0.5 rounded-full">
              {data?.tickets.open ?? 0} new
            </span>
          </div>
          <div className="space-y-0 divide-y divide-border">
            {RECENT_TICKETS.map((ticket) => (
              <div key={ticket.id} className="flex items-center justify-between py-3 first:pt-0 last:pb-0">
                <div className="flex items-center gap-3 min-w-0">
                  <div
                    className={`w-2 h-2 rounded-full flex-shrink-0 ${
                      ticket.priority === 'high'
                        ? 'bg-error'
                        : ticket.priority === 'medium'
                          ? 'bg-warning'
                          : 'bg-text-muted'
                    }`}
                  />
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-text-primary truncate">{ticket.title}</p>
                    <p className="text-xs text-text-muted">
                      {ticket.customer} &middot; {ticket.time}
                    </p>
                  </div>
                </div>
                <span
                  className={`text-[11px] font-medium px-2.5 py-0.5 rounded-full flex-shrink-0 ${
                    STATUS_STYLES[ticket.status] ?? STATUS_STYLES.open
                  }`}
                >
                  {ticket.status}
                </span>
              </div>
            ))}
          </div>
        </Card>

        {/* Top Agents */}
        <Card>
          <h3 className="text-base font-semibold text-text-primary mb-4">Top Agents</h3>
          <div className="space-y-4">
            {TOP_AGENTS.map((agent) => (
              <div key={agent.rank} className="flex items-center gap-3">
                <span className="text-xs font-bold text-text-muted w-4">{agent.rank}</span>
                <div
                  className={`w-8 h-8 rounded-full ${agent.color} flex items-center justify-center flex-shrink-0`}
                >
                  <span className="text-white text-xs font-semibold">{agent.initials}</span>
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-text-primary">{agent.name}</p>
                  <p className="text-xs text-text-muted">
                    {agent.resolved} resolved &middot; {agent.csat} CSAT
                  </p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* AI & KB Stats */}
      {data && (
        <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
                <Bot size={16} className="text-brand" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">AI Usage</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Completions</span>
                <span className="font-medium text-text-primary">{data.ai_usage.total_completions.toLocaleString()}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Tokens used</span>
                <span className="font-medium text-text-primary">{(data.ai_usage.total_tokens / 1000).toFixed(0)}K</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Cost (30d)</span>
                <span className="font-medium text-text-primary">${data.ai_usage.estimated_cost_usd.toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Avg confidence</span>
                <span className="font-medium text-text-primary">{Math.round(data.ai_usage.avg_confidence * 100)}%</span>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-success/10 flex items-center justify-center">
                <AlertCircle size={16} className="text-success" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">Knowledge Base</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Documents</span>
                <span className="font-medium text-text-primary">{data.knowledge_base.total_documents}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Chunks</span>
                <span className="font-medium text-text-primary">{data.knowledge_base.total_chunks.toLocaleString()}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Retrieval accuracy</span>
                <span className="font-medium text-text-primary">{Math.round(data.knowledge_base.avg_retrieval_score * 100)}%</span>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-warning/10 flex items-center justify-center">
                <User size={16} className="text-warning" />
              </div>
              <h4 className="text-sm font-semibold text-text-primary">Customer Satisfaction</h4>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">CSAT Score</span>
                <span className="font-medium text-text-primary">{data.performance.customer_satisfaction_score}/5.0</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">First response</span>
                <span className="font-medium text-text-primary">{data.performance.avg_first_response_time_seconds}s</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">AI resolved</span>
                <span className="font-medium text-text-primary">{data.conversations.ai_resolved}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-text-muted">Human resolved</span>
                <span className="font-medium text-text-primary">{data.conversations.human_resolved}</span>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
