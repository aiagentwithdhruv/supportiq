from app.repositories.base_repo import BaseRepository


class KnowledgeDocumentRepository(BaseRepository):
    """Database access for knowledge base documents."""

    def __init__(self):
        super().__init__("knowledge_documents")

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        query = self.table.select("*", count="exact").eq("tenant_id", tenant_id).is_("deleted_at", "null")
        if status:
            query = query.eq("status", status)

        offset = (page - 1) * page_size
        query = query.order("created_at", desc=True).range(offset, offset + page_size - 1)
        result = query.execute()
        return result.data or [], result.count or 0

    async def soft_delete(self, doc_id: str) -> bool:
        from datetime import datetime, timezone

        result = self.table.update({"deleted_at": datetime.now(timezone.utc).isoformat()}).eq("id", doc_id).execute()
        return bool(result.data)

    async def update_status(self, doc_id: str, status: str, chunk_count: int | None = None) -> dict | None:
        updates: dict = {"status": status}
        if chunk_count is not None:
            updates["chunk_count"] = chunk_count
        return await self.update(doc_id, updates)


class KnowledgeChunkRepository(BaseRepository):
    """Database access for knowledge chunks (embeddings)."""

    def __init__(self):
        super().__init__("knowledge_chunks")

    async def create_batch(self, chunks: list[dict]) -> int:
        if not chunks:
            return 0
        result = self.table.insert(chunks).execute()
        return len(result.data) if result.data else 0

    async def delete_by_document(self, document_id: str) -> int:
        result = self.table.delete().eq("document_id", document_id).execute()
        return len(result.data) if result.data else 0

    async def search_similar(
        self,
        tenant_id: str,
        query_embedding: list[float],
        match_count: int = 5,
        match_threshold: float = 0.7,
    ) -> list[dict]:
        """Vector similarity search using the match_knowledge_chunks DB function."""
        result = self.client.rpc(
            "match_knowledge_chunks",
            {
                "query_embedding": query_embedding,
                "match_tenant_id": tenant_id,
                "match_count": match_count,
                "match_threshold": match_threshold,
            },
        ).execute()
        return result.data or []
