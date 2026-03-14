import type { TicketStatus, Priority, AgentStatus } from '@/components/ui/badge';
import type { UserRole } from '@/lib/constants';

// ─── Auth ────────────────────────────────────────────────────────────────────

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: 'bearer';
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  name: string;
  email: string;
  password: string;
  role: UserRole;
}

// ─── User ────────────────────────────────────────────────────────────────────

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  tenant_id: string;
  avatar_url?: string;
  created_at: string;
  updated_at: string;
}

// ─── Ticket ──────────────────────────────────────────────────────────────────

export interface Ticket {
  id: string;
  tenant_id: string;
  customer_id: string;
  agent_id?: string;
  conversation_id?: string;
  title: string;
  description: string;
  status: TicketStatus;
  priority: Priority;
  tags: string[];
  created_at: string;
  updated_at: string;
  resolved_at?: string;
}

export interface TicketListItem {
  id: string;
  title: string;
  status: TicketStatus;
  priority: Priority;
  created_at: string;
  updated_at: string;
  agent_name?: string;
}

// ─── Conversation & Messages ──────────────────────────────────────────────────

export type MessageRole = 'user' | 'agent' | 'ai';

export interface Message {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  sources?: KnowledgeChunkReference[];
  created_at: string;
}

export interface Conversation {
  id: string;
  tenant_id: string;
  customer_id: string;
  channel: 'web' | 'email' | 'api';
  status: 'active' | 'closed';
  ticket_id?: string;
  messages: Message[];
  created_at: string;
  updated_at: string;
}

// ─── Knowledge Base ───────────────────────────────────────────────────────────

export type DocumentStatus = 'pending' | 'processing' | 'ready' | 'error';

export interface KnowledgeDocument {
  id: string;
  tenant_id: string;
  title: string;
  file_name: string;
  file_type: 'pdf' | 'txt' | 'md' | 'docx';
  file_size_bytes: number;
  status: DocumentStatus;
  chunk_count: number;
  collection?: string;
  created_at: string;
  updated_at: string;
}

export interface KnowledgeChunkReference {
  document_id: string;
  document_title: string;
  chunk_text: string;
  score: number;
}

// ─── Agent (Support Staff) ────────────────────────────────────────────────────

export interface Agent {
  id: string;
  user_id: string;
  tenant_id: string;
  name: string;
  email: string;
  status: AgentStatus;
  skills: string[];
  open_ticket_count: number;
  created_at: string;
}

// ─── Analytics ────────────────────────────────────────────────────────────────

export interface DashboardMetrics {
  open_tickets: number;
  active_conversations: number;
  total_agents: number;
  resolved_today: number;
  avg_resolution_hours: number;
  ai_resolution_rate: number;
}

// ─── Pagination ────────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  page_size: number;
  has_next: boolean;
}
