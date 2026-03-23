import json
import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from app.core.config import get_settings
from app.integrations.supabase_client import get_supabase_client
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.schemas.common import BaseResponse
from app.services.chat_service import ChatService

logger = logging.getLogger("app.routes.chat")

router = APIRouter(prefix="/chat", tags=["chat"])

chat_service = ChatService()
conversation_repo = ConversationRepository()
message_repo = MessageRepository()


async def _ensure_customer(user_id: str, tenant_id: str) -> str:
    """Ensure a customer record exists for this user. Returns customer_id."""
    client = get_supabase_client()
    if not client:
        return user_id

    # Check if already a customer
    existing = client.table("customers").select("id").eq("id", user_id).execute()
    if existing.data:
        return existing.data[0]["id"]

    # Look up user info to copy into customer record
    user = client.table("users").select("email, display_name").eq("id", user_id).execute()
    if not user.data:
        # user_id might itself be a valid customer_id — let the FK check handle it
        return user_id

    # Create customer from user
    user_data = user.data[0]
    customer = client.table("customers").insert({
        "id": user_id,  # use same UUID so the mapping is 1:1
        "tenant_id": tenant_id,
        "email": user_data["email"],
        "display_name": user_data.get("display_name", ""),
    }).execute()

    if customer.data:
        logger.info(f"Auto-created customer record for user {user_id}")
        return customer.data[0]["id"]
    return user_id


class CreateConversationRequest(BaseModel):
    tenant_id: str
    customer_id: str
    subject: str = "New conversation"


class ChatCompletionRequest(BaseModel):
    conversation_id: str
    content: str
    tenant_id: str


@router.post("/conversations", response_model=BaseResponse)
async def create_conversation(body: CreateConversationRequest) -> BaseResponse:
    """Create a new conversation. Auto-creates customer record if needed."""
    # Ensure a customer record exists (creates one from users table if needed)
    customer_id = await _ensure_customer(body.customer_id, body.tenant_id)

    data = {
        "tenant_id": body.tenant_id,
        "customer_id": customer_id,
        "subject": body.subject,
        "channel": "chat",
        "status": "open",
    }

    result = await conversation_repo.create(data)
    return BaseResponse(data=result)


@router.websocket("/ws/{conversation_id}")
async def websocket_chat(websocket: WebSocket, conversation_id: str, token: str = Query(default="")) -> None:
    """WebSocket endpoint for real-time chat with AI.
    Auth via query param: ws://host/api/v1/chat/ws/{id}?token=JWT
    """
    settings = get_settings()
    if settings.JWT_SECRET and token:
        try:
            from jose import jwt as jose_jwt
            jose_jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"], audience="authenticated")
        except Exception:
            await websocket.close(code=4001, reason="Invalid token")
            return
    elif settings.JWT_SECRET and not token:
        await websocket.close(code=4001, reason="Token required")
        return

    await websocket.accept()
    logger.info(f"WebSocket connected: conversation={conversation_id}")

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            user_content = message.get("content", "")
            tenant_id = message.get("tenant_id", "")

            if not user_content:
                continue

            # Store user message
            await message_repo.create({
                "tenant_id": tenant_id,
                "conversation_id": conversation_id,
                "content": user_content,
                "sender_type": "customer",
            })

            # Generate AI response
            try:
                result = await chat_service.generate_response(
                    conversation_id=conversation_id,
                    user_message=user_content,
                    tenant_id=tenant_id,
                )

                ai_content = result.get("content", "I couldn't process your request.")

                # Store AI message
                await message_repo.create({
                    "tenant_id": tenant_id,
                    "conversation_id": conversation_id,
                    "content": ai_content,
                    "sender_type": "ai",
                })

                response = {
                    "id": str(uuid.uuid4()),
                    "conversation_id": conversation_id,
                    "content": ai_content,
                    "sender_type": "ai",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "sources": result.get("sources", []),
                }
                await websocket.send_text(json.dumps(response))

            except Exception as e:
                logger.error(f"Chat error: {e}", exc_info=True)
                error_response = {
                    "id": str(uuid.uuid4()),
                    "conversation_id": conversation_id,
                    "content": "I'm sorry, something went wrong. Please try again.",
                    "sender_type": "ai",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "sources": [],
                    "error": True,
                }
                await websocket.send_text(json.dumps(error_response))

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: conversation={conversation_id}")


@router.post("/completions", response_model=BaseResponse)
async def chat_completions(body: ChatCompletionRequest) -> BaseResponse:
    """Non-streaming chat completion endpoint."""
    # Store user message
    await message_repo.create({
        "tenant_id": body.tenant_id,
        "conversation_id": body.conversation_id,
        "content": body.content,
        "sender_type": "customer",
    })

    result = await chat_service.generate_response(
        conversation_id=body.conversation_id,
        user_message=body.content,
        tenant_id=body.tenant_id,
    )

    # Store AI message
    await message_repo.create({
        "tenant_id": body.tenant_id,
        "conversation_id": body.conversation_id,
        "content": result.get("content", ""),
        "sender_type": "ai",
    })

    return BaseResponse(
        data={
            "conversation_id": body.conversation_id,
            "message": {
                "id": str(uuid.uuid4()),
                "content": result["content"],
                "sender_type": "ai",
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
            "sources": result.get("sources", []),
            "usage": result.get("usage", {}),
        },
    )
