from enum import Enum

from pydantic import BaseModel


class DocumentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    status: DocumentStatus
    message: str = "Document uploaded successfully. Processing will begin shortly."


class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size_bytes: int
    status: DocumentStatus
    collection_id: str | None = None
    chunk_count: int = 0
    created_at: str
    updated_at: str


class CollectionCreate(BaseModel):
    name: str
    description: str | None = None


class CollectionResponse(BaseModel):
    id: str
    name: str
    description: str | None = None
    document_count: int = 0
    created_at: str
