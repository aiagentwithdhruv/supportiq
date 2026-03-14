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

router = APIRouter(prefix="/copilot", tags=["copilot"])


@router.post("/suggest-reply", response_model=BaseResponse)
async def suggest_reply(
    body: SuggestReplyRequest,
    _user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Generate a suggested reply for the agent based on conversation context and KB."""
    return BaseResponse(
        data=SuggestReplyResponse(
            suggested_reply=(
                "Thank you for reaching out. Based on our records, I can see the issue "
                "you're experiencing. Let me walk you through the resolution steps:\n\n"
                "1. Navigate to Settings > Account\n"
                "2. Click 'Reset Password'\n"
                "3. Check your email (including spam folder)\n\n"
                "If the issue persists, I can escalate this to our technical team."
            ),
            confidence=0.87,
            sources=["FAQ.pdf (chunk-012)", "Troubleshooting Guide.pdf (chunk-045)"],
        ).model_dump(),
    )


@router.post("/summarize", response_model=BaseResponse)
async def summarize(
    body: SummarizeRequest,
    _user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Summarize a conversation or ticket."""
    return BaseResponse(
        data=SummarizeResponse(
            summary=(
                "Customer reported inability to reset their password. "
                "The reset email is not being received. Agent verified the email address "
                "on file is correct. Issue may be related to email delivery delays."
            ),
            key_points=[
                "Password reset email not received",
                "Email address on file is correct",
                "Potential email delivery issue",
            ],
            sentiment="frustrated",
        ).model_dump(),
    )


@router.post("/retrieve-kb", response_model=BaseResponse)
async def retrieve_kb(
    body: RetrieveKBRequest,
    _user: CurrentUser = Depends(get_current_user),
) -> BaseResponse:
    """Search the knowledge base for relevant content."""
    return BaseResponse(
        data=RetrieveKBResponse(
            results=[
                KBResult(
                    chunk_id="chunk-012",
                    content="To reset your password, go to Settings > Account > Reset Password. A reset link will be sent to your registered email.",
                    score=0.94,
                    document_id="doc-001",
                    document_name="FAQ.pdf",
                ),
                KBResult(
                    chunk_id="chunk-045",
                    content="If the password reset email does not arrive within 5 minutes, check your spam folder. You can also contact support for a manual reset.",
                    score=0.88,
                    document_id="doc-001",
                    document_name="FAQ.pdf",
                ),
            ],
        ).model_dump(),
    )
