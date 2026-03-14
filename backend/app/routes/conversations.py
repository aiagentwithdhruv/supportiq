from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query

from app.core.security import CurrentUser, get_current_user
from app.schemas.common import BaseResponse
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationUpdate,
    MessageCreate,
    MessageResponse,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])

_NOW = lambda: datetime.now(timezone.utc).isoformat()

_MOCK_CONVERSATIONS = [
    {
        "id": "conv-001",
        "title": "Password reset help",
        "status": "active",
        "channel": "web",
        "customer_id": "cust-001",
        "assigned_agent_id": "agent-001",
        "created_at": "2026-03-14T10:00:00Z",
        "updated_at": "2026-03-14T10:15:00Z",
    },
    {
        "id": "conv-002",
        "title": "Billing inquiry",
        "status": "active",
        "channel": "web",
        "customer_id": "cust-002",
        "assigned_agent_id": None,
        "created_at": "2026-03-14T09:30:00Z",
        "updated_at": "2026-03-14T09:45:00Z",
    },
]

_MOCK_MESSAGES = [
    {
        "id": "msg-001",
        "conversation_id": "conv-001",
        "content": "Hi, I cannot reset my password.",
        "sender_type": "customer",
        "sender_id": "cust-001",
        "created_at": "2026-03-14T10:00:00Z",
    },
    {
        "id": "msg-002",
        "conversation_id": "conv-001",
        "content": "I can help you with that. Let me look into your account.",
        "sender_type": "ai",
        "sender_id": None,
        "created_at": "2026-03-14T10:00:05Z",
    },
]


@router.get("", response_model=BaseResponse)
async def list_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """List conversations with optional filtering."""
    filtered = _MOCK_CONVERSATIONS
    if status:
        filtered = [c for c in filtered if c["status"] == status]

    return BaseResponse(
        data={
            "items": [ConversationResponse(**c).model_dump() for c in filtered],
            "total": len(filtered),
            "page": page,
            "page_size": page_size,
        },
    )


@router.post("", response_model=BaseResponse)
async def create_conversation(
    body: ConversationCreate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Start a new conversation."""
    conv = ConversationResponse(
        id="conv-new-001",
        title=body.title,
        status="active",
        channel=body.channel,
        customer_id=body.customer_id or _user.id,
        created_at=_NOW(),
        updated_at=_NOW(),
    )
    return BaseResponse(message="Conversation created", data=conv.model_dump())


@router.get("/{conversation_id}", response_model=BaseResponse)
async def get_conversation(
    conversation_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get a single conversation by ID."""
    for c in _MOCK_CONVERSATIONS:
        if c["id"] == conversation_id:
            return BaseResponse(data=ConversationResponse(**c).model_dump())

    return BaseResponse(
        data=ConversationResponse(
            id=conversation_id,
            title="Conversation",
            status="active",
            channel="web",
            created_at=_NOW(),
            updated_at=_NOW(),
        ).model_dump(),
    )


@router.patch("/{conversation_id}", response_model=BaseResponse)
async def update_conversation(
    conversation_id: str,
    body: ConversationUpdate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Update conversation status or assignment."""
    conv = ConversationResponse(
        id=conversation_id,
        title=body.title or "Updated conversation",
        status=body.status or "active",
        channel="web",
        assigned_agent_id=body.assigned_agent_id,
        created_at="2026-03-14T10:00:00Z",
        updated_at=_NOW(),
    )
    return BaseResponse(message="Conversation updated", data=conv.model_dump())


@router.get("/{conversation_id}/messages", response_model=BaseResponse)
async def list_messages(
    conversation_id: str,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Get all messages in a conversation."""
    messages = [m for m in _MOCK_MESSAGES if m["conversation_id"] == conversation_id]
    return BaseResponse(
        data={
            "items": [MessageResponse(**m).model_dump() for m in messages],
            "total": len(messages),
        },
    )


@router.post("/{conversation_id}/messages", response_model=BaseResponse)
async def create_message(
    conversation_id: str,
    body: MessageCreate,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Send a message in a conversation."""
    msg = MessageResponse(
        id="msg-new-001",
        conversation_id=conversation_id,
        content=body.content,
        sender_type=body.sender_type,
        sender_id=_user.id,
        created_at=_NOW(),
    )
    return BaseResponse(message="Message sent", data=msg.model_dump())
