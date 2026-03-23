from fastapi import APIRouter, Depends, HTTPException

from app.core.security import CurrentUser, Role, require_role
from app.repositories.agent_repo import AgentRepository
from app.schemas.common import BaseResponse

router = APIRouter(prefix="/admin", tags=["admin"])

agent_repo = AgentRepository()

# AI config stored in-memory per tenant (persisted per server restart)
# In production, store in a tenant_settings table
_ai_configs: dict[str, dict] = {}

_DEFAULT_AI_CONFIG = {
    "model": "gpt-4o-mini",
    "temperature": 0.3,
    "max_tokens": 1024,
    "system_prompt": "You are a helpful customer support assistant.",
    "auto_suggest_replies": True,
    "confidence_threshold": 0.8,
    "max_context_chunks": 5,
    "embedding_model": "gemini-embedding-2-preview",
}


@router.get("/agents", response_model=BaseResponse)
async def list_agents(
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """List all support agents for this tenant."""
    agents = await agent_repo.list_by_tenant(user.tenant_id)
    return BaseResponse(data={"items": agents, "total": len(agents)})


@router.get("/agents/{agent_id}", response_model=BaseResponse)
async def get_agent(
    agent_id: str,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Get a single agent by ID."""
    agent = await agent_repo.get_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Agent not found"})
    return BaseResponse(data=agent)


@router.patch("/agents/{agent_id}", response_model=BaseResponse)
async def update_agent(
    agent_id: str,
    body: dict,
    _user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Update agent profile (status, skills, capacity)."""
    clean = {k: v for k, v in body.items() if v is not None}
    result = await agent_repo.update(agent_id, clean)
    if not result:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Agent not found"})
    return BaseResponse(message="Agent updated", data=result)


@router.get("/config/ai", response_model=BaseResponse)
async def get_ai_config(
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Get current AI configuration for this tenant."""
    config = _ai_configs.get(user.tenant_id, _DEFAULT_AI_CONFIG.copy())
    return BaseResponse(data=config)


@router.patch("/config/ai", response_model=BaseResponse)
async def update_ai_config(
    body: dict,
    user: CurrentUser = Depends(require_role(Role.ADMIN)),
) -> BaseResponse:
    """Update AI configuration (model, temperature, prompts, etc.)."""
    config = _ai_configs.get(user.tenant_id, _DEFAULT_AI_CONFIG.copy())
    config.update({k: v for k, v in body.items() if v is not None})
    _ai_configs[user.tenant_id] = config
    return BaseResponse(message="AI config updated", data=config)
