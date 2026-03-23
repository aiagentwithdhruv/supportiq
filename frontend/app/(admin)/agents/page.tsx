'use client';

import { useEffect, useState, useCallback } from 'react';
import { api } from '@/lib/api';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Avatar } from '@/components/ui/avatar';
import { UserPlus, Loader2 } from 'lucide-react';

type AgentStatus = 'available' | 'busy' | 'offline';

interface Agent {
  id: string;
  user_id: string;
  tenant_id: string;
  status: AgentStatus;
  skills: string[];
  capacity: number;
  created_at: string;
  users: {
    email: string;
    display_name: string;
  };
}

interface AgentsResponse {
  data: {
    items: Agent[];
    total: number;
  };
}

// Map API status to Badge component status
const STATUS_TO_BADGE: Record<AgentStatus, 'online' | 'busy' | 'offline'> = {
  available: 'online',
  busy: 'busy',
  offline: 'offline',
};

const STATUS_OPTIONS: AgentStatus[] = ['available', 'busy', 'offline'];

export default function AgentsPage() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);

  const fetchAgents = useCallback(async () => {
    try {
      setError(null);
      const res = await api.get<AgentsResponse>('/admin/agents');
      setAgents(res.data.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load agents');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAgents();
  }, [fetchAgents]);

  async function handleStatusChange(agentId: string, newStatus: AgentStatus) {
    setSavingId(agentId);
    try {
      await api.patch(`/admin/agents/${agentId}`, { status: newStatus });
      setAgents((prev) =>
        prev.map((a) => (a.id === agentId ? { ...a, status: newStatus } : a))
      );
      setEditingId(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update agent');
    } finally {
      setSavingId(null);
    }
  }

  return (
    <div>
      <PageHeader
        title="Agents"
        description="Manage support agents and their assignments"
        action={
          <Button
            size="sm"
            onClick={() => alert('Invite Agent functionality coming soon.')}
          >
            <UserPlus size={16} className="mr-1.5" />
            Invite Agent
          </Button>
        }
      />

      {error && (
        <div className="mt-4 rounded-md bg-error/10 px-4 py-3 text-sm text-error">
          {error}
        </div>
      )}

      <Card className="mt-4">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 size={24} className="animate-spin text-text-muted" />
          </div>
        ) : agents.length === 0 ? (
          <div className="py-12 text-center text-sm text-text-muted">
            No agents yet
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                  Agent
                </th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                  Status
                </th>
                <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wide">
                  Capacity
                </th>
                <th className="py-3 px-4" />
              </tr>
            </thead>
            <tbody>
              {agents.map((agent) => (
                <tr
                  key={agent.id}
                  className="border-b border-border last:border-0 hover:bg-bg transition-colors"
                >
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-3">
                      <Avatar
                        name={agent.users.display_name || agent.users.email}
                        size="sm"
                      />
                      <div>
                        <p className="font-medium text-text-primary">
                          {agent.users.display_name || 'Unnamed Agent'}
                        </p>
                        <p className="text-xs text-text-muted">
                          {agent.users.email}
                        </p>
                      </div>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    {editingId === agent.id ? (
                      <select
                        value={agent.status}
                        disabled={savingId === agent.id}
                        onChange={(e) =>
                          handleStatusChange(
                            agent.id,
                            e.target.value as AgentStatus
                          )
                        }
                        className="rounded-md border border-input-border bg-surface px-2 py-1 text-xs text-text-primary focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20"
                      >
                        {STATUS_OPTIONS.map((s) => (
                          <option key={s} value={s}>
                            {s.charAt(0).toUpperCase() + s.slice(1)}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <Badge status={STATUS_TO_BADGE[agent.status]} />
                    )}
                  </td>
                  <td className="py-3 px-4 text-text-primary">
                    {agent.capacity}
                  </td>
                  <td className="py-3 px-4 text-right">
                    <Button
                      variant="tertiary"
                      size="sm"
                      onClick={() =>
                        setEditingId(editingId === agent.id ? null : agent.id)
                      }
                    >
                      {editingId === agent.id ? 'Cancel' : 'Edit'}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
