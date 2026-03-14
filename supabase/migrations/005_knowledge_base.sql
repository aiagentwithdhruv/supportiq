-- 005_knowledge_base.sql
-- Knowledge base documents and chunks (for RAG)

-- ============================================================
-- KNOWLEDGE DOCUMENTS (source files for RAG)
-- ============================================================
CREATE TABLE knowledge_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    source_type TEXT NOT NULL DEFAULT 'upload',  -- upload, url, api
    source_ref TEXT,  -- file path, URL, etc.
    status document_status_enum NOT NULL DEFAULT 'pending',
    version INT NOT NULL DEFAULT 1,
    file_size_bytes BIGINT,
    mime_type TEXT,
    chunk_count INT DEFAULT 0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ  -- soft delete
);

CREATE INDEX idx_kb_docs_tenant ON knowledge_documents(tenant_id);
CREATE INDEX idx_kb_docs_status ON knowledge_documents(status);
CREATE INDEX idx_kb_docs_source ON knowledge_documents(source_type);
CREATE INDEX idx_kb_docs_active ON knowledge_documents(tenant_id)
    WHERE deleted_at IS NULL;

-- ============================================================
-- KNOWLEDGE CHUNKS (embedded text segments for vector search)
-- ============================================================
CREATE TABLE knowledge_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES knowledge_documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding vector(768),  -- Gemini Embedding 2 Preview dimension
    chunk_index INT NOT NULL DEFAULT 0,
    token_count INT,
    metadata JSONB DEFAULT '{}',  -- page, section, title, headings
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_kb_chunks_document ON knowledge_chunks(document_id);
CREATE INDEX idx_kb_chunks_tenant ON knowledge_chunks(tenant_id);

-- HNSW index for fast similarity search
CREATE INDEX idx_kb_chunks_embedding ON knowledge_chunks
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);
