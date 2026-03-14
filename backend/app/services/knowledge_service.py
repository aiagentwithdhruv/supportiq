class KnowledgeService:
    """Business logic for knowledge base management and ingestion."""

    async def upload_document(self, filename: str, content: bytes, collection_id: str | None = None) -> dict | None:
        # TODO: Upload file to S3
        # TODO: Create document record with status=pending
        # TODO: Trigger async ingestion worker
        return None

    async def get_document(self, document_id: str) -> dict | None:
        # TODO: Fetch document metadata from repository
        return None

    async def list_documents(self, collection_id: str | None = None) -> dict | None:
        # TODO: List documents, optionally filtered by collection
        return None

    async def delete_document(self, document_id: str) -> None:
        # TODO: Delete document chunks from pgvector
        # TODO: Delete file from S3
        # TODO: Remove document record
        pass

    async def create_collection(self, name: str, description: str | None = None) -> dict | None:
        # TODO: Create collection via repository
        return None

    async def list_collections(self) -> list[dict]:
        # TODO: Fetch all collections with document counts
        return []

    async def ingest_document(self, document_id: str) -> None:
        # TODO: Parse document (PDF/text extraction)
        # TODO: Chunk content with overlap
        # TODO: Generate embeddings via OpenAI
        # TODO: Store chunks + embeddings in pgvector
        # TODO: Update document status to ready
        pass
