from enum import Enum

from pydantic import BaseModel


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    CLOSED = "closed"
    ARCHIVED = "archived"


class ConversationCreate(BaseModel):
    title: str | None = None
    customer_id: str | None = None
    channel: str = "web"


class ConversationUpdate(BaseModel):
    title: str | None = None
    status: ConversationStatus | None = None
    assigned_agent_id: str | None = None


class ConversationResponse(BaseModel):
    id: str
    title: str | None = None
    status: ConversationStatus
    channel: str
    customer_id: str | None = None
    assigned_agent_id: str | None = None
    created_at: str
    updated_at: str


class MessageCreate(BaseModel):
    content: str
    sender_type: str = "customer"  # "customer" | "agent" | "ai"


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    content: str
    sender_type: str
    sender_id: str | None = None
    created_at: str
