import logging

from app.integrations.openai_client import get_llm_client
from app.repositories.knowledge_repo import KnowledgeChunkRepository

logger = logging.getLogger("app.services.rag")


class RAGService:
    """Embedding generation, vector retrieval, and context assembly for RAG."""

    def __init__(self):
        self._chunk_repo = KnowledgeChunkRepository()

    async def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding vector using the configured LLM provider."""
        client = get_llm_client()
        if not client.is_configured:
            logger.warning("LLM client not configured, returning empty embedding")
            return []
        return await client.create_embedding(text)

    async def retrieve_chunks(
        self,
        query: str,
        tenant_id: str,
        top_k: int = 5,
        threshold: float = 0.5,
    ) -> list[dict]:
        """Generate query embedding and retrieve similar KB chunks."""
        embedding = await self.generate_embedding(query)
        if not embedding:
            return []

        chunks = await self._chunk_repo.search_similar(
            tenant_id=tenant_id,
            query_embedding=embedding,
            match_count=top_k,
            match_threshold=threshold,
        )
        logger.info(f"RAG retrieved {len(chunks)} chunks for query (tenant={tenant_id})")
        return chunks

    def assemble_context(self, chunks: list[dict], max_tokens: int = 2000) -> str:
        """Concatenate chunk contents within token budget."""
        if not chunks:
            return ""

        parts = []
        token_count = 0

        for i, chunk in enumerate(chunks, 1):
            content = chunk.get("content", "")
            # Rough estimate: 1 token ≈ 4 chars
            chunk_tokens = len(content) // 4
            if token_count + chunk_tokens > max_tokens:
                break
            parts.append(f"[Source {i}]: {content}")
            token_count += chunk_tokens

        return "\n\n".join(parts)

    def chunk_text(
        self, text: str, chunk_size: int = 500, overlap: int = 50
    ) -> list[str]:
        """Split text into overlapping chunks at sentence boundaries."""
        if not text:
            return []

        # Split into sentences
        sentences = []
        for part in text.replace("\n\n", ". ").split(". "):
            s = part.strip()
            if s:
                sentences.append(s + ".")

        chunks = []
        current_chunk: list[str] = []
        current_len = 0

        for sentence in sentences:
            s_len = len(sentence)
            if current_len + s_len > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                # Keep overlap
                overlap_chunk: list[str] = []
                overlap_len = 0
                for s in reversed(current_chunk):
                    if overlap_len + len(s) > overlap:
                        break
                    overlap_chunk.insert(0, s)
                    overlap_len += len(s)
                current_chunk = overlap_chunk
                current_len = overlap_len

            current_chunk.append(sentence)
            current_len += s_len

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks
