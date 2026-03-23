import logging
import uuid
from datetime import datetime, timezone

from app.repositories.ticket_repo import TicketRepository
from app.repositories.agent_repo import AgentRepository

logger = logging.getLogger("app.services.ticket")

ticket_repo = TicketRepository()
agent_repo = AgentRepository()

# Round-robin counter per tenant
_rr_index: dict[str, int] = {}


class TicketService:
    """Business logic for ticket management."""

    async def create_ticket(
        self,
        tenant_id: str,
        subject: str,
        description: str,
        customer_id: str | None = None,
        priority: str = "medium",
        conversation_id: str | None = None,
        tags: list[str] | None = None,
        auto_assign: bool = True,
    ) -> dict | None:
        now = datetime.now(timezone.utc).isoformat()
        ticket_data = {
            "id": str(uuid.uuid4()),
            "tenant_id": tenant_id,
            "subject": subject,
            "summary": description,
            "status": "open",
            "priority": priority,
            "customer_id": customer_id,
            "conversation_id": conversation_id,
            "tags": tags or [],
            "created_at": now,
            "updated_at": now,
        }

        if auto_assign:
            agent = await self._round_robin_agent(tenant_id)
            if agent:
                ticket_data["assigned_agent_id"] = agent["id"]

        result = await ticket_repo.create(ticket_data)
        logger.info(f"Ticket created: {ticket_data['id']} assigned={ticket_data.get('assigned_agent_id')}")
        return result

    async def update_ticket(self, ticket_id: str, updates: dict) -> dict | None:
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        # Remove None values
        clean = {k: v for k, v in updates.items() if v is not None}
        return await ticket_repo.update(ticket_id, clean)

    async def list_tickets(
        self,
        tenant_id: str,
        status: str | None = None,
        priority: str | None = None,
        assigned_agent_id: str | None = None,
        customer_id: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        return await ticket_repo.list_by_tenant(
            tenant_id=tenant_id,
            status=status,
            priority=priority,
            assigned_agent_id=assigned_agent_id,
            customer_id=customer_id,
            page=page,
            page_size=page_size,
        )

    async def get_ticket(self, ticket_id: str) -> dict | None:
        return await ticket_repo.get_by_id(ticket_id)

    async def auto_create_from_conversation(
        self,
        tenant_id: str,
        conversation_id: str,
        subject: str = "Support request from chat",
        description: str = "",
        customer_id: str | None = None,
    ) -> dict | None:
        # Check if ticket already exists for this conversation
        existing = await ticket_repo.get_by_conversation(conversation_id)
        if existing:
            return existing

        return await self.create_ticket(
            tenant_id=tenant_id,
            subject=subject,
            description=description or "Auto-created from chat conversation",
            customer_id=customer_id,
            conversation_id=conversation_id,
            priority="medium",
            auto_assign=True,
        )

    async def assign_agent(self, ticket_id: str, agent_id: str | None = None, tenant_id: str | None = None) -> dict | None:
        if not agent_id and tenant_id:
            agent = await self._round_robin_agent(tenant_id)
            if agent:
                agent_id = agent["id"]

        if agent_id:
            return await ticket_repo.update(ticket_id, {
                "assigned_agent_id": agent_id,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })
        return None

    async def _round_robin_agent(self, tenant_id: str) -> dict | None:
        agents = await agent_repo.get_available(tenant_id)
        if not agents:
            return None

        idx = _rr_index.get(tenant_id, 0)
        agent = agents[idx % len(agents)]
        _rr_index[tenant_id] = idx + 1
        return agent
