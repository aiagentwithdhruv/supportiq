-- 009_seed_data.sql
-- Seed data for development and testing

-- Default tenant
INSERT INTO tenants (id, name, slug, settings) VALUES
    ('00000000-0000-0000-0000-000000000001', 'SupportIQ Demo', 'supportiq-demo', '{"plan": "pro", "max_agents": 10}');

-- Admin user (link to Supabase Auth user manually or via signup flow)
INSERT INTO users (id, tenant_id, email, display_name, role) VALUES
    ('00000000-0000-0000-0000-000000000010', '00000000-0000-0000-0000-000000000001', 'admin@supportiq.demo', 'Admin User', 'admin');

-- Agent user
INSERT INTO users (id, tenant_id, email, display_name, role) VALUES
    ('00000000-0000-0000-0000-000000000011', '00000000-0000-0000-0000-000000000001', 'agent@supportiq.demo', 'Support Agent', 'agent');

-- Agent record
INSERT INTO agents (id, tenant_id, user_id, display_name, status, skills) VALUES
    ('00000000-0000-0000-0000-000000000020', '00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000011', 'Support Agent', 'available', '["general", "billing", "technical"]');

-- Sample customer
INSERT INTO customers (id, tenant_id, email, display_name) VALUES
    ('00000000-0000-0000-0000-000000000030', '00000000-0000-0000-0000-000000000001', 'customer@example.com', 'Jane Doe');

-- Sample conversation
INSERT INTO conversations (id, tenant_id, customer_id, channel, status, subject) VALUES
    ('00000000-0000-0000-0000-000000000040', '00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000030', 'chat', 'open', 'Help with billing');

-- Sample messages
INSERT INTO messages (tenant_id, conversation_id, sender_type, sender_id, content) VALUES
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000040', 'customer', '00000000-0000-0000-0000-000000000030', 'Hi, I have a question about my last invoice.'),
    ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000040', 'ai', NULL, 'Hello Jane! I''d be happy to help with your billing question. Could you tell me which invoice you''re referring to?');

-- Sample ticket
INSERT INTO tickets (id, tenant_id, conversation_id, customer_id, subject, status, priority) VALUES
    ('00000000-0000-0000-0000-000000000050', '00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000040', '00000000-0000-0000-0000-000000000030', 'Billing inquiry - Invoice #1234', 'open', 'medium');
