import logging

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, Role, require_role
from app.integrations.supabase_client import get_supabase_client
from app.schemas.common import BaseResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])
logger = logging.getLogger("app.routes.analytics")


async def _count(table: str, tenant_id: str, extra_filters: dict | None = None) -> int:
    client = get_supabase_client()
    if not client:
        return 0
    query = client.table(table).select("*", count="exact").eq("tenant_id", tenant_id)
    if extra_filters:
        for k, v in extra_filters.items():
            query = query.eq(k, v)
    result = query.limit(0).execute()
    return result.count or 0


@router.get("/dashboard", response_model=BaseResponse)
async def dashboard(
    user: CurrentUser = Depends(require_role(Role.ADMIN, Role.AGENT)),
) -> BaseResponse:
    """Get analytics dashboard metrics from real data."""
    tid = user.tenant_id
    client = get_supabase_client()

    # Ticket counts (enum: open, pending, resolved, closed)
    total_tickets = await _count("tickets", tid)
    open_tickets = await _count("tickets", tid, {"status": "open"})
    pending_tickets = await _count("tickets", tid, {"status": "pending"})
    resolved_tickets = await _count("tickets", tid, {"status": "resolved"})
    closed_tickets = await _count("tickets", tid, {"status": "closed"})

    # Conversation counts
    total_conversations = await _count("conversations", tid)

    # Knowledge base counts
    total_documents = await _count("knowledge_documents", tid)
    total_chunks = await _count("knowledge_chunks", tid)

    # Agent count
    total_agents = await _count("agents", tid)

    # Customer count
    total_customers = await _count("customers", tid)

    # Messages count
    total_messages = 0
    if client:
        try:
            result = client.table("messages").select("*", count="exact").limit(0).execute()
            total_messages = result.count or 0
        except Exception:
            pass

    return BaseResponse(
        data={
            "tickets": {
                "total": total_tickets,
                "open": open_tickets,
                "pending": pending_tickets,
                "resolved": resolved_tickets,
                "closed": closed_tickets,
            },
            "conversations": {
                "total": total_conversations,
                "active": 0,
            },
            "knowledge_base": {
                "total_documents": total_documents,
                "total_chunks": total_chunks,
            },
            "team": {
                "total_agents": total_agents,
                "total_customers": total_customers,
            },
            "messages": {
                "total": total_messages,
            },
            "period": "all_time",
        },
    )
