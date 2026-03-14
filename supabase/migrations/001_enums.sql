-- 001_enums.sql
-- Create all enum types used across the schema

CREATE TYPE channel_enum AS ENUM (
    'chat', 'email', 'whatsapp', 'sms', 'slack', 'teams', 'voice', 'video'
);

CREATE TYPE sender_type_enum AS ENUM (
    'customer', 'agent', 'system', 'ai'
);

CREATE TYPE ticket_status_enum AS ENUM (
    'open', 'pending', 'resolved', 'closed'
);

CREATE TYPE priority_enum AS ENUM (
    'low', 'medium', 'high', 'urgent'
);

CREATE TYPE document_status_enum AS ENUM (
    'pending', 'processing', 'ready', 'failed'
);

CREATE TYPE user_role_enum AS ENUM (
    'admin', 'agent', 'viewer', 'api'
);

CREATE TYPE agent_status_enum AS ENUM (
    'available', 'busy', 'offline'
);

CREATE TYPE conversation_status_enum AS ENUM (
    'open', 'pending', 'closed'
);
