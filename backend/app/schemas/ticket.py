from enum import Enum

from pydantic import BaseModel


class TicketStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING = "waiting"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketCreate(BaseModel):
    subject: str
    description: str
    priority: TicketPriority = TicketPriority.MEDIUM
    customer_email: str | None = None
    conversation_id: str | None = None
    tags: list[str] = []


class TicketUpdate(BaseModel):
    subject: str | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_agent_id: str | None = None
    tags: list[str] | None = None


class TicketResponse(BaseModel):
    id: str
    subject: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    assigned_agent_id: str | None = None
    customer_id: str | None = None
    conversation_id: str | None = None
    tags: list[str] = []
    created_at: str
    updated_at: str


class TicketMessageCreate(BaseModel):
    content: str
    sender_type: str = "agent"  # "agent" | "customer" | "system"


class TicketListResponse(BaseModel):
    items: list[TicketResponse]
    total: int
    page: int
    page_size: int
