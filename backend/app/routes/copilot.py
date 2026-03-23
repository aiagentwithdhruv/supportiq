from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, Role, get_current_user, require_role
from app.schemas.common import BaseResponse
from app.schemas.copilot import (
    KBResult,
    RetrieveKBRequest,
    RetrieveKBResponse,
    SuggestReplyRequest,
    SuggestReplyResponse,
    SummarizeRequest,
    SummarizeResponse,
)
from app.services.copilot_service import CopilotService

router = APIRouter(prefix="/copilot", tags=["copilot"])

copilot_service = CopilotService()


@router.post("/suggest-reply", response_model=BaseResponse)
async def suggest_reply(
    body: SuggestReplyRequest,
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Generate a suggested reply for the agent based on conversation context and KB."""
    result = await copilot_service.suggest_reply(
        conversation_id=body.conversation_id,
        tenant_id=user.tenant_id,
        ticket_id=body.ticket_id,
        context_messages=body.context_messages,
    )
    return BaseResponse(
        data=SuggestReplyResponse(
            suggested_reply=result["suggested_reply"],
            confidence=result["confidence"],
            sources=result["sources"],
        ).model_dump(),
    )


@router.post("/summarize", response_model=BaseResponse)
async def summarize(
    body: SummarizeRequest,
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Summarize a conversation or ticket."""
    result = await copilot_service.summarize(
        conversation_id=body.conversation_id,
        tenant_id=user.tenant_id,
    )
    return BaseResponse(
        data=SummarizeResponse(
            summary=result["summary"],
            key_points=result["key_points"],
            sentiment=result["sentiment"],
        ).model_dump(),
    )


@router.post("/retrieve-kb", response_model=BaseResponse)
async def retrieve_kb(
    body: RetrieveKBRequest,
    user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Search the knowledge base for relevant content."""
    results = await copilot_service.retrieve_kb(
        query=body.query,
        tenant_id=user.tenant_id,
        top_k=body.top_k,
    )
    return BaseResponse(
        data=RetrieveKBResponse(
            results=[KBResult(**r) for r in results],
        ).model_dump(),
    )
