-- 006_supporting_tables.sql
-- Audit logs, API keys, AI decision logs

-- ============================================================
-- AUDIT LOGS (user action trail)
-- ============================================================
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    actor_id UUID,  -- user who performed the action
    action TEXT NOT NULL,
    resource_type TEXT NOT NULL,  -- ticket, conversation, knowledge_document, etc.
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_audit_tenant ON audit_logs(tenant_id);
CREATE INDEX idx_audit_actor ON audit_logs(actor_id);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type, resource_id);
CREATE INDEX idx_audit_created ON audit_logs(created_at DESC);

-- ============================================================
-- API KEYS (developer/partner access)
-- ============================================================
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    key_hash TEXT NOT NULL,  -- bcrypt or sha256 hash of the key
    key_prefix TEXT NOT NULL,  -- first 8 chars for identification
    scopes JSONB DEFAULT '["read"]',
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_used_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ
);

CREATE INDEX idx_api_keys_tenant ON api_keys(tenant_id);
CREATE INDEX idx_api_keys_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_active ON api_keys(tenant_id)
    WHERE revoked_at IS NULL;

-- ============================================================
-- AI DECISION LOGS (every AI decision for compliance/debugging)
-- ============================================================
CREATE TABLE ai_decision_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    ticket_id UUID REFERENCES tickets(id) ON DELETE SET NULL,
    conversation_id UUID REFERENCES conversations(id) ON DELETE SET NULL,
    customer_id UUID REFERENCES customers(id) ON DELETE SET NULL,
    agent_type TEXT NOT NULL,  -- intent_classification, routing, resolution, rag_retrieval
    model TEXT NOT NULL,       -- gpt-4o, haiku-4-5, text-embedding-3-small
    input_tokens INT DEFAULT 0,
    output_tokens INT DEFAULT 0,
    decision JSONB DEFAULT '{}',
    confidence FLOAT,
    cost_usd FLOAT DEFAULT 0,
    latency_ms INT DEFAULT 0,
    success BOOLEAN NOT NULL DEFAULT true,
    error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_ai_logs_tenant ON ai_decision_logs(tenant_id);
CREATE INDEX idx_ai_logs_agent_type ON ai_decision_logs(agent_type);
CREATE INDEX idx_ai_logs_conversation ON ai_decision_logs(conversation_id);
CREATE INDEX idx_ai_logs_created ON ai_decision_logs(created_at DESC);
