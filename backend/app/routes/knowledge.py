import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.core.security import CurrentUser, Role, get_current_user, require_role
from app.schemas.common import BaseResponse
from app.schemas.knowledge import DocumentUploadResponse
from app.services.knowledge_service import KnowledgeService

logger = logging.getLogger("app.routes.knowledge")

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

knowledge_service = KnowledgeService()


@router.get("/documents", response_model=BaseResponse)
async def list_documents(
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List all knowledge base documents for the tenant."""
    tenant_id = user.tenant_id
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Missing tenant_id")

    result = await knowledge_service.list_documents(
        tenant_id=tenant_id,
        status=status,
        page=page,
        page_size=page_size,
    )
    return BaseResponse(data=result)


@router.post("/documents", response_model=BaseResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Upload a document to the knowledge base.

    Accepts multipart/form-data with a file. Parses, chunks, embeds,
    and stores the document for RAG retrieval.
    """
    tenant_id = user.tenant_id
    if not tenant_id:
        raise HTTPException(status_code=400, detail="Missing tenant_id")

    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    # Validate file extension
    valid_extensions = {
        ".pdf", ".txt",  # text
        ".png", ".jpg", ".jpeg", ".gif", ".webp",  # image
        ".mp3", ".wav", ".m4a", ".webm", ".ogg",  # audio
        ".mp4", ".mov", ".avi", ".mkv",  # video
    }
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if f".{ext}" not in valid_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '.{ext}'. Supported: {', '.join(sorted(valid_extensions))}",
        )

    # Read file content
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    # Validate file size (100MB for video, 25MB for audio, 50MB for others)
    if ext in ("mp4", "mov", "avi", "mkv"):
        max_size = 100 * 1024 * 1024
    elif ext in ("mp3", "wav", "m4a", "webm", "ogg"):
        max_size = 25 * 1024 * 1024
    else:
        max_size = 50 * 1024 * 1024
    if len(content) > max_size:
        raise HTTPException(status_code=413, detail=f"File too large (max {max_size // (1024*1024)}MB)")

    content_type = file.content_type or "text/plain"

    try:
        doc = await knowledge_service.upload_document(
            tenant_id=tenant_id,
            file_content=content,
            filename=file.filename,
            content_type=content_type,
        )

        return BaseResponse(
            message="Document uploaded and processed successfully",
            data=DocumentUploadResponse(
                id=doc["id"],
                filename=file.filename,
                status=doc.get("status", "ready"),
            ).model_dump(),
        )

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Document upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}", response_model=BaseResponse)
async def get_document(
    document_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get a single document by ID."""
    doc = await knowledge_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return BaseResponse(data=doc)


@router.delete("/documents/{document_id}", response_model=BaseResponse)
async def delete_document(
    document_id: str,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Delete a document and its chunks from the knowledge base."""
    # Verify doc exists first
    doc = await knowledge_service.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    deleted = await knowledge_service.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=500, detail="Failed to delete document")

    return BaseResponse(message=f"Document {document_id} deleted")
