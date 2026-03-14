from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, Role, require_role
from app.schemas.common import BaseResponse

router = APIRouter(prefix="/admin", tags=["admin"])


_MOCK_AGENTS = [
    {
        "id": "agent-001",
        "full_name": "Sarah Chen",
        "email": "sarah@company.com",
        "status": "online",
        "active_tickets": 5,
        "skills": ["billing", "technical"],
        "max_concurrent_tickets": 10,
    },
    {
        "id": "agent-002",
        "full_name": "James Wilson",
        "email": "james@company.com",
        "status": "away",
        "active_tickets": 3,
        "skills": ["general", "onboarding"],
        "max_concurrent_tickets": 8,
    },
]

_MOCK_AI_CONFIG = {
    "model": "gpt-4o",
    "temperature": 0.3,
    "max_tokens": 1024,
    "system_prompt": "You are a helpful customer support assistant.",
    "auto_suggest_replies": True,
    "confidence_threshold": 0.8,
    "max_context_chunks": 5,
    "embedding_model": "text-embedding-3-small",
}


@router.get("/agents", response_model=BaseResponse)
async def list_agents(
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """List all support agents."""
    return BaseResponse(data={"items": _MOCK_AGENTS, "total": len(_MOCK_AGENTS)})


@router.patch("/agents/{agent_id}", response_model=BaseResponse)
async def update_agent(
    agent_id: str,
    body: dict,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Update agent profile (status, skills, capacity)."""
    agent = {**_MOCK_AGENTS[0], "id": agent_id}
    agent.update({k: v for k, v in body.items() if v is not None})
    return BaseResponse(message="Agent updated", data=agent)


@router.get("/config/ai", response_model=BaseResponse)
async def get_ai_config(
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Get current AI configuration."""
    return BaseResponse(data=_MOCK_AI_CONFIG)


@router.patch("/config/ai", response_model=BaseResponse)
async def update_ai_config(
    body: dict,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Update AI configuration (model, temperature, prompts, etc.)."""
    config = {**_MOCK_AI_CONFIG}
    config.update({k: v for k, v in body.items() if v is not None})
    return BaseResponse(message="AI config updated", data=config)
