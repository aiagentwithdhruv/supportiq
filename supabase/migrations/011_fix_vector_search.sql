-- 011_fix_vector_search.sql
-- Fix duplicate match_knowledge_chunks functions causing PGRST203 ambiguity error

-- Drop ALL overloads of this function
DROP FUNCTION IF EXISTS match_knowledge_chunks(vector, uuid, int, float);
DROP FUNCTION IF EXISTS match_knowledge_chunks(vector, uuid, float, int);
DROP FUNCTION IF EXISTS match_knowledge_chunks(vector(768), uuid, int, float);
DROP FUNCTION IF EXISTS match_knowledge_chunks(vector(768), uuid, float, int);

-- Recreate with single unambiguous signature
CREATE OR REPLACE FUNCTION match_knowledge_chunks(
  query_embedding vector(768),
  match_tenant_id uuid,
  match_threshold float DEFAULT 0.5,
  match_count int DEFAULT 5
)
RETURNS TABLE (
  id uuid,
  document_id uuid,
  content text,
  chunk_index int,
  metadata jsonb,
  similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
  RETURN QUERY
  SELECT
    kc.id,
    kc.document_id,
    kc.content,
    kc.chunk_index,
    kc.metadata,
    1 - (kc.embedding <=> query_embedding) as similarity
  FROM knowledge_chunks kc
  JOIN knowledge_documents kd ON kd.id = kc.document_id
  WHERE kc.tenant_id = match_tenant_id
    AND kd.status = 'ready'
    AND kd.deleted_at IS NULL
    AND 1 - (kc.embedding <=> query_embedding) > match_threshold
  ORDER BY kc.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
