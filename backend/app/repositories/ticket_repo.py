from app.repositories.base_repo import BaseRepository


class TicketRepository(BaseRepository):
    """Database access for ticket records."""

    def __init__(self):
        super().__init__("tickets")

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
        priority: str | None = None,
        assigned_agent_id: str | None = None,
        customer_id: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        filters = {"tenant_id": tenant_id}
        if status:
            filters["status"] = status
        if priority:
            filters["priority"] = priority
        if assigned_agent_id:
            filters["assigned_agent_id"] = assigned_agent_id
        if customer_id:
            filters["customer_id"] = customer_id

        return await self.list_with_pagination(filters=filters, page=page, page_size=page_size)

    async def get_by_conversation(self, conversation_id: str) -> dict | None:
        result = self.table.select("*").eq("conversation_id", conversation_id).limit(1).execute()
        return result.data[0] if result.data else None

    async def count_by_status(self, tenant_id: str) -> dict:
        """Get ticket counts grouped by status for a tenant."""
        result = self.table.select("status", count="exact").eq("tenant_id", tenant_id).execute()
        counts = {"open": 0, "pending": 0, "resolved": 0, "closed": 0}
        if result.data:
            for row in result.data:
                s = row.get("status")
                if s in counts:
                    counts[s] += 1
        return counts
