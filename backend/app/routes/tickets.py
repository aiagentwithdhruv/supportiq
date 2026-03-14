from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user
from app.schemas.common import BaseResponse
from app.schemas.ticket import (
    TicketCreate,
    TicketListResponse,
    TicketMessageCreate,
    TicketResponse,
    TicketUpdate,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])

_NOW = lambda: datetime.now(timezone.utc).isoformat()

_MOCK_TICKETS: list[dict] = [
    {
        "id": "tkt-001",
        "subject": "Cannot reset password",
        "description": "I tried resetting my password but the email never arrives.",
        "status": "open",
        "priority": "high",
        "assigned_agent_id": "agent-001",
        "customer_id": "cust-001",
        "conversation_id": "conv-001",
        "tags": ["auth", "password"],
        "created_at": "2026-03-14T10:00:00Z",
        "updated_at": "2026-03-14T10:00:00Z",
    },
    {
        "id": "tkt-002",
        "subject": "Billing discrepancy",
        "description": "I was charged twice for the same subscription.",
        "status": "in_progress",
        "priority": "urgent",
        "assigned_agent_id": "agent-002",
        "customer_id": "cust-002",
        "conversation_id": None,
        "tags": ["billing"],
        "created_at": "2026-03-14T09:30:00Z",
        "updated_at": "2026-03-14T11:00:00Z",
    },
]


@router.get("", response_model=BaseResponse)
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    priority: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List tickets with optional filtering."""
    filtered = _MOCK_TICKETS
    if status:
        filtered = [t for t in filtered if t["status"] == status]
    if priority:
        filtered = [t for t in filtered if t["priority"] == priority]

    return BaseResponse(
        data=TicketListResponse(
            items=[TicketResponse(**t) for t in filtered],
            total=len(filtered),
            page=page,
            page_size=page_size,
        ).model_dump(),
    )


@router.post("", response_model=BaseResponse)
async def create_ticket(
    body: TicketCreate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Create a new support ticket."""
    ticket = TicketResponse(
        id="tkt-new-001",
        subject=body.subject,
        description=body.description,
        status="open",
        priority=body.priority,
        customer_id=_user.id,
        conversation_id=body.conversation_id,
        tags=body.tags,
        created_at=_NOW(),
        updated_at=_NOW(),
    )
    return BaseResponse(message="Ticket created", data=ticket.model_dump())


@router.get("/{ticket_id}", response_model=BaseResponse)
async def get_ticket(
    ticket_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get a single ticket by ID."""
    for t in _MOCK_TICKETS:
        if t["id"] == ticket_id:
            return BaseResponse(data=TicketResponse(**t).model_dump())

    return BaseResponse(
        data=TicketResponse(
            id=ticket_id,
            subject="Sample ticket",
            description="This is a placeholder ticket.",
            status="open",
            priority="medium",
            tags=[],
            created_at=_NOW(),
            updated_at=_NOW(),
        ).model_dump(),
    )


@router.patch("/{ticket_id}", response_model=BaseResponse)
async def update_ticket(
    ticket_id: str,
    body: TicketUpdate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Update ticket fields (status, priority, assignment, etc.)."""
    ticket = TicketResponse(
        id=ticket_id,
        subject=body.subject or "Updated ticket",
        description="Ticket updated successfully.",
        status=body.status or "open",
        priority=body.priority or "medium",
        assigned_agent_id=body.assigned_agent_id,
        tags=body.tags or [],
        created_at="2026-03-14T10:00:00Z",
        updated_at=_NOW(),
    )
    return BaseResponse(message="Ticket updated", data=ticket.model_dump())


@router.post("/{ticket_id}/messages", response_model=BaseResponse)
async def add_ticket_message(
    ticket_id: str,
    body: TicketMessageCreate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Add a message to a ticket thread."""
    return BaseResponse(
        message="Message added",
        data={
            "id": "msg-tkt-001",
            "ticket_id": ticket_id,
            "content": body.content,
            "sender_type": body.sender_type,
            "sender_id": _user.id,
            "created_at": _NOW(),
        },
    )
