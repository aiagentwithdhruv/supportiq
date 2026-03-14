import type { TicketStatus, Priority, AgentStatus } from '@/components/ui/badge';

export const TICKET_STATUSES: TicketStatus[] = ['open', 'in_progress', 'resolved', 'closed'];

export const TICKET_PRIORITIES: Priority[] = ['low', 'medium', 'high', 'urgent'];

export const AGENT_STATUSES: AgentStatus[] = ['online', 'busy', 'offline'];

export const USER_ROLES = {
  CUSTOMER: 'customer',
  AGENT: 'agent',
  ADMIN: 'admin',
} as const;

export type UserRole = (typeof USER_ROLES)[keyof typeof USER_ROLES];

export const ROUTES = {
  // Auth
  LOGIN: '/login',
  SIGNUP: '/signup',
  // User
  CHAT: '/chat',
  TICKETS: '/tickets',
  HELP: '/help',
  // Admin
  DASHBOARD: '/dashboard',
  KNOWLEDGE: '/knowledge',
  AGENTS: '/agents',
  SETTINGS: '/settings',
} as const;

export const API_PATHS = {
  AUTH: {
    LOGIN: '/auth/login',
    SIGNUP: '/auth/signup',
    REFRESH: '/auth/refresh',
  },
  TICKETS: '/tickets',
  CONVERSATIONS: '/conversations',
  KNOWLEDGE: '/knowledge/documents',
  COPILOT: {
    SUGGEST: '/copilot/suggest-reply',
    SUMMARIZE: '/copilot/summarize',
    RETRIEVE: '/copilot/retrieve-kb',
  },
  ADMIN: {
    AGENTS: '/admin/agents',
    CONFIG: '/admin/config/ai',
  },
  ANALYTICS: '/analytics/dashboard',
  HEALTH: '/health',
} as const;
