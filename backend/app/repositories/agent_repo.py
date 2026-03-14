from app.repositories.base_repo import BaseRepository


class AgentRepository(BaseRepository):
    """Database access for agent records."""

    def __init__(self):
        super().__init__("agents")

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
    ) -> list[dict]:
        query = self.table.select("*, users(email, display_name)").eq("tenant_id", tenant_id)
        if status:
            query = query.eq("status", status)
        result = query.order("created_at", desc=True).execute()
        return result.data or []

    async def get_available(self, tenant_id: str) -> list[dict]:
        """Get agents currently available for ticket assignment."""
        result = (
            self.table.select("*")
            .eq("tenant_id", tenant_id)
            .eq("status", "available")
            .execute()
        )
        return result.data or []

    async def update_status(self, agent_id: str, status: str) -> dict | None:
        return await self.update(agent_id, {"status": status})
