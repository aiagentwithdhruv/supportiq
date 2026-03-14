-- 007_rls_policies.sql
-- Row Level Security policies for multi-tenant isolation
--
-- Pattern: All tenant-scoped tables use app.current_tenant_id
-- set via SET LOCAL at the start of each request.
--
-- The service_role key bypasses RLS entirely (used by backend).
-- These policies protect against direct client access via anon/authenticated keys.

-- ============================================================
-- Enable RLS on all tables
-- ============================================================
ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE api_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_decision_logs ENABLE ROW LEVEL SECURITY;

-- ============================================================
-- Tenant isolation policies (authenticated users see own tenant only)
-- ============================================================

-- Tenants: users can only read their own tenant
CREATE POLICY tenants_isolation ON tenants
    FOR ALL USING (
        id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Users: scoped to tenant
CREATE POLICY users_isolation ON users
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Agents: scoped to tenant
CREATE POLICY agents_isolation ON agents
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Customers: scoped to tenant
CREATE POLICY customers_isolation ON customers
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Conversations: scoped to tenant
CREATE POLICY conversations_isolation ON conversations
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Messages: scoped to tenant
CREATE POLICY messages_isolation ON messages
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Tickets: scoped to tenant
CREATE POLICY tickets_isolation ON tickets
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Knowledge documents: scoped to tenant
CREATE POLICY kb_docs_isolation ON knowledge_documents
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Knowledge chunks: scoped to tenant
CREATE POLICY kb_chunks_isolation ON knowledge_chunks
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- Audit logs: scoped to tenant (admin read only)
CREATE POLICY audit_isolation ON audit_logs
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- API keys: scoped to tenant (admin only)
CREATE POLICY api_keys_isolation ON api_keys
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );

-- AI decision logs: scoped to tenant
CREATE POLICY ai_logs_isolation ON ai_decision_logs
    FOR ALL USING (
        tenant_id = current_setting('app.current_tenant_id', true)::uuid
    );
