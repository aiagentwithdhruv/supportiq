import { clsx } from 'clsx';

type TicketStatus = 'open' | 'in_progress' | 'resolved' | 'closed';
type AgentStatus = 'online' | 'busy' | 'offline';
type Priority = 'low' | 'medium' | 'high' | 'urgent';

interface BadgeProps {
  status?: TicketStatus | AgentStatus;
  priority?: Priority;
  label?: string;
  className?: string;
}

const STATUS_STYLES: Record<TicketStatus | AgentStatus, string> = {
  open: 'bg-brand/10 text-brand',
  in_progress: 'bg-warning/10 text-warning',
  resolved: 'bg-success/10 text-success',
  closed: 'bg-border text-text-muted',
  online: 'bg-success/10 text-success',
  busy: 'bg-warning/10 text-warning',
  offline: 'bg-border text-text-muted',
};

const STATUS_LABELS: Record<TicketStatus | AgentStatus, string> = {
  open: 'Open',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  closed: 'Closed',
  online: 'Online',
  busy: 'Busy',
  offline: 'Offline',
};

const PRIORITY_STYLES: Record<Priority, string> = {
  low: 'bg-border text-text-muted',
  medium: 'bg-brand/10 text-brand',
  high: 'bg-warning/10 text-warning',
  urgent: 'bg-error/10 text-error',
};

const PRIORITY_LABELS: Record<Priority, string> = {
  low: 'Low',
  medium: 'Medium',
  high: 'High',
  urgent: 'Urgent',
};

function Badge({ status, priority, label, className }: BadgeProps) {
  let styles = '';
  let text = label ?? '';

  if (status) {
    styles = STATUS_STYLES[status];
    text = label ?? STATUS_LABELS[status];
  } else if (priority) {
    styles = PRIORITY_STYLES[priority];
    text = label ?? PRIORITY_LABELS[priority];
  }

  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium',
        styles,
        className
      )}
    >
      {text}
    </span>
  );
}

export { Badge };
export type { BadgeProps, TicketStatus, AgentStatus, Priority };
