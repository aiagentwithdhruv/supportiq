from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, Role, get_current_user, require_role
from app.schemas.common import BaseResponse
from app.schemas.knowledge import (
    CollectionCreate,
    CollectionResponse,
    DocumentResponse,
    DocumentUploadResponse,
)

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

_NOW = lambda: datetime.now(timezone.utc).isoformat()

_MOCK_DOCUMENTS = [
    {
        "id": "doc-001",
        "filename": "FAQ.pdf",
        "file_type": "application/pdf",
        "file_size_bytes": 245_000,
        "status": "ready",
        "collection_id": "col-001",
        "chunk_count": 42,
        "created_at": "2026-03-14T08:00:00Z",
        "updated_at": "2026-03-14T08:05:00Z",
    },
    {
        "id": "doc-002",
        "filename": "Product Guide.pdf",
        "file_type": "application/pdf",
        "file_size_bytes": 1_200_000,
        "status": "processing",
        "collection_id": "col-001",
        "chunk_count": 0,
        "created_at": "2026-03-14T09:00:00Z",
        "updated_at": "2026-03-14T09:00:30Z",
    },
]

_MOCK_COLLECTIONS = [
    {
        "id": "col-001",
        "name": "General Support",
        "description": "FAQs and product documentation",
        "document_count": 2,
        "created_at": "2026-03-14T07:00:00Z",
    },
]


@router.get("/documents", response_model=BaseResponse)
async def list_documents(
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List all knowledge base documents."""
    return BaseResponse(
        data={
            "items": [DocumentResponse(**d).model_dump() for d in _MOCK_DOCUMENTS],
            "total": len(_MOCK_DOCUMENTS),
        },
    )


@router.post("/documents", response_model=BaseResponse)
async def upload_document(
    _user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Upload a document to the knowledge base.

    In production this accepts multipart/form-data with the file.
    For MVP, returns a mock upload response.
    """
    return BaseResponse(
        message="Document uploaded",
        data=DocumentUploadResponse(
            id="doc-new-001",
            filename="uploaded_document.pdf",
            status="pending",
        ).model_dump(),
    )


@router.get("/documents/{document_id}", response_model=BaseResponse)
async def get_document(
    document_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get a single document by ID."""
    for d in _MOCK_DOCUMENTS:
        if d["id"] == document_id:
            return BaseResponse(data=DocumentResponse(**d).model_dump())

    return BaseResponse(
        data=DocumentResponse(
            id=document_id,
            filename="unknown.pdf",
            file_type="application/pdf",
            file_size_bytes=0,
            status="pending",
            chunk_count=0,
            created_at=_NOW(),
            updated_at=_NOW(),
        ).model_dump(),
    )


@router.delete("/documents/{document_id}", response_model=BaseResponse)
async def delete_document(
    document_id: str,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Delete a document and its chunks from the knowledge base."""
    return BaseResponse(message=f"Document {document_id} deleted")


@router.get("/collections", response_model=BaseResponse)
async def list_collections(
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List all document collections."""
    return BaseResponse(
        data={
            "items": [CollectionResponse(**c).model_dump() for c in _MOCK_COLLECTIONS],
            "total": len(_MOCK_COLLECTIONS),
        },
    )


@router.post("/collections", response_model=BaseResponse)
async def create_collection(
    body: CollectionCreate,
    _user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Create a new document collection."""
    col = CollectionResponse(
        id="col-new-001",
        name=body.name,
        description=body.description,
        document_count=0,
        created_at=_NOW(),
    )
    return BaseResponse(message="Collection created", data=col.model_dump())
