from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.security import CurrentUser, Role, get_current_user, require_role
from app.schemas.common import BaseResponse
from app.schemas.ticket import (
    TicketCreate,
    TicketListResponse,
    TicketMessageCreate,
    TicketResponse,
    TicketUpdate,
)
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])

ticket_service = TicketService()


@router.get("", response_model=BaseResponse)
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    priority: str | None = None,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List tickets — admin/agent see all, customer sees own."""
    customer_id = None
    assigned_agent_id = None

    if user.role == Role.VIEWER:
        customer_id = user.id
    elif user.role == Role.AGENT:
        assigned_agent_id = user.id

    items, total = await ticket_service.list_tickets(
        tenant_id=user.tenant_id,
        status=status,
        priority=priority,
        assigned_agent_id=assigned_agent_id,
        customer_id=customer_id,
        page=page,
        page_size=page_size,
    )

    return BaseResponse(
        data=TicketListResponse(
            items=[TicketResponse(**t) for t in items],
            total=total,
            page=page,
            page_size=page_size,
        ).model_dump(),
    )


@router.post("", response_model=BaseResponse)
async def create_ticket(
    body: TicketCreate,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Create a new support ticket."""
    result = await ticket_service.create_ticket(
        tenant_id=user.tenant_id,
        subject=body.subject,
        description=body.description,
        customer_id=user.id,
        priority=body.priority.value,
        conversation_id=body.conversation_id,
        tags=body.tags,
    )
    if not result:
        raise HTTPException(status_code=500, detail={"code": "CREATE_FAILED", "message": "Failed to create ticket"})

    return BaseResponse(message="Ticket created", data=TicketResponse(**result).model_dump())


@router.get("/{ticket_id}", response_model=BaseResponse)
async def get_ticket(
    ticket_id: str,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get a single ticket by ID."""
    ticket = await ticket_service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Ticket not found"})

    # Customers can only see their own tickets
    if user.role == Role.VIEWER and ticket.get("customer_id") != user.id:
        raise HTTPException(status_code=403, detail={"code": "FORBIDDEN", "message": "Access denied"})

    return BaseResponse(data=TicketResponse(**ticket).model_dump())


@router.patch("/{ticket_id}", response_model=BaseResponse)
async def update_ticket(
    ticket_id: str,
    body: TicketUpdate,
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Update ticket fields — admin/agent only."""
    updates = body.model_dump(exclude_none=True)
    # Convert enums to strings
    if "status" in updates:
        updates["status"] = updates["status"].value
    if "priority" in updates:
        updates["priority"] = updates["priority"].value

    result = await ticket_service.update_ticket(ticket_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Ticket not found"})

    return BaseResponse(message="Ticket updated", data=TicketResponse(**result).model_dump())


@router.post("/{ticket_id}/assign", response_model=BaseResponse)
async def assign_ticket(
    ticket_id: str,
    agent_id: str | None = None,
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Assign ticket to agent — admin only. Omit agent_id for round-robin."""
    result = await ticket_service.assign_agent(
        ticket_id=ticket_id,
        agent_id=agent_id,
        tenant_id=user.tenant_id,
    )
    if not result:
        raise HTTPException(status_code=404, detail={"code": "ASSIGN_FAILED", "message": "No agents available or ticket not found"})

    return BaseResponse(message="Ticket assigned", data=TicketResponse(**result).model_dump())


@router.post("/{ticket_id}/messages", response_model=BaseResponse)
async def add_ticket_message(
    ticket_id: str,
    body: TicketMessageCreate,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Add a message to a ticket thread."""
    # For now store via conversation messages table
    from app.repositories.message_repo import MessageRepository
    import uuid
    from datetime import datetime, timezone

    msg_repo = MessageRepository()
    ticket = await ticket_service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Ticket not found"})

    message = await msg_repo.create({
        "id": str(uuid.uuid4()),
        "conversation_id": ticket.get("conversation_id") or ticket_id,
        "content": body.content,
        "role": body.sender_type,
        "sender_id": user.id,
        "tenant_id": user.tenant_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })

    return BaseResponse(message="Message added", data=message)
