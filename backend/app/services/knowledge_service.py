import logging
from datetime import datetime, timezone

from app.integrations.openai_client import get_llm_client
from app.processors.audio_processor import is_audio, process_audio
from app.processors.image_processor import is_image, process_image
from app.processors.video_processor import is_video, process_video
from app.repositories.knowledge_repo import (
    KnowledgeChunkRepository,
    KnowledgeDocumentRepository,
)
from app.services.rag_service import RAGService

logger = logging.getLogger("app.services.knowledge")


def _detect_modality(filename: str, content_type: str) -> str:
    """Detect file modality from filename extension or MIME type."""
    if is_image(filename):
        return "image"
    if is_audio(filename):
        return "audio"
    if is_video(filename):
        return "video"
    if content_type == "application/pdf" or filename.lower().endswith(".pdf"):
        return "pdf"
    return "text"


class KnowledgeService:
    """Business logic for knowledge base management and ingestion.

    Supports 5 modalities: text, PDF, image, audio, video.
    Non-text modalities are converted to text first (vision/transcription),
    then chunked and embedded like text.
    """

    def __init__(self):
        self._doc_repo = KnowledgeDocumentRepository()
        self._chunk_repo = KnowledgeChunkRepository()
        self._rag = RAGService()

    async def upload_document(
        self,
        tenant_id: str,
        file_content: bytes,
        filename: str,
        content_type: str,
    ) -> dict:
        """Upload, parse, chunk, embed, and store a document.

        Pipeline:
        - Text/PDF: parse -> chunk -> embed -> store
        - Image: vision describe -> embed description -> store
        - Audio: whisper transcribe -> chunk -> embed -> store
        - Video: extract frames -> vision describe each -> embed -> store
        """
        modality = _detect_modality(filename, content_type)

        # 1. Create document record with status=processing
        doc_data = {
            "tenant_id": tenant_id,
            "title": filename,
            "source_type": modality,
            "status": "processing",
            "mime_type": content_type,
            "file_size_bytes": len(file_content),
            "metadata": {"modality": modality},
        }
        doc = await self._doc_repo.create(doc_data)
        if not doc:
            raise RuntimeError("Failed to create document record")

        doc_id = doc["id"]

        try:
            # 2. Convert to text based on modality
            text = await self._extract_text(file_content, filename, content_type, modality)
            if not text or not text.strip():
                await self._doc_repo.update_status(doc_id, "failed")
                raise ValueError(f"No content extracted from {filename}")

            # 3. Chunk text (images/short videos may produce single chunk)
            if modality in ("image",):
                # Images produce a single description — treat as one chunk
                chunks = [text]
            else:
                chunks = self._rag.chunk_text(text, chunk_size=1024, overlap=200)

            if not chunks:
                await self._doc_repo.update_status(doc_id, "failed")
                raise ValueError(f"No chunks generated from {filename}")

            logger.info(f"Document {doc_id} ({modality}): {len(text)} chars -> {len(chunks)} chunks")

            # 4. Generate embeddings for each chunk
            llm = get_llm_client()
            if not llm.is_configured:
                await self._doc_repo.update_status(doc_id, "failed")
                raise RuntimeError("LLM client not configured for embeddings")

            chunk_records = []
            for i, chunk_text in enumerate(chunks):
                embedding = await llm.create_embedding(chunk_text)
                if not embedding:
                    logger.warning(f"Empty embedding for chunk {i} of doc {doc_id}, skipping")
                    continue

                chunk_records.append({
                    "tenant_id": tenant_id,
                    "document_id": doc_id,
                    "content": chunk_text,
                    "embedding": embedding,
                    "chunk_index": i,
                    "token_count": len(chunk_text) // 4,
                    "metadata": {
                        "filename": filename,
                        "modality": modality,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                    },
                })

            # 5. Batch insert chunks with embeddings
            if not chunk_records:
                await self._doc_repo.update_status(doc_id, "failed")
                raise RuntimeError(f"No embeddings generated for {filename}")

            inserted = await self._chunk_repo.create_batch(chunk_records)
            logger.info(f"Document {doc_id}: inserted {inserted} chunks with embeddings")

            # 6. Update document status to ready
            await self._doc_repo.update_status(doc_id, "ready", chunk_count=inserted)

            doc = await self._doc_repo.get_by_id(doc_id)
            return doc or {"id": doc_id, "status": "ready", "chunk_count": inserted}

        except Exception as e:
            logger.error(f"Ingestion failed for doc {doc_id}: {e}", exc_info=True)
            try:
                await self._doc_repo.update_status(doc_id, "failed")
            except Exception:
                pass
            raise

    async def _extract_text(
        self,
        content: bytes,
        filename: str,
        content_type: str,
        modality: str,
    ) -> str:
        """Extract text from any modality."""
        if modality == "image":
            return await process_image(content, filename)
        if modality == "audio":
            return await process_audio(content, filename)
        if modality == "video":
            return await process_video(content, filename)
        if modality == "pdf":
            return self._parse_pdf(content)
        # Default: plain text
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            return content.decode("latin-1")

    def _parse_pdf(self, content: bytes) -> str:
        """Extract text from a PDF file using PyPDF2."""
        try:
            import io
            from PyPDF2 import PdfReader

            reader = PdfReader(io.BytesIO(content))
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n\n".join(pages)
        except ImportError:
            logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
            raise RuntimeError("PDF parsing requires PyPDF2. Install with: pip install PyPDF2")
        except Exception as e:
            logger.error(f"PDF parsing failed: {e}")
            raise ValueError(f"Failed to parse PDF: {e}")

    async def list_documents(
        self,
        tenant_id: str,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        """List documents for a tenant with pagination."""
        items, total = await self._doc_repo.list_by_tenant(
            tenant_id=tenant_id,
            status=status,
            page=page,
            page_size=page_size,
        )
        return {"items": items, "total": total, "page": page, "page_size": page_size}

    async def get_document(self, document_id: str) -> dict | None:
        """Get a single document by ID."""
        return await self._doc_repo.get_by_id(document_id)

    async def delete_document(self, document_id: str) -> bool:
        """Soft-delete a document and hard-delete its chunks."""
        deleted_chunks = await self._chunk_repo.delete_by_document(document_id)
        logger.info(f"Deleted {deleted_chunks} chunks for document {document_id}")
        result = await self._doc_repo.soft_delete(document_id)
        return result
