from app.repositories.base_repo import BaseRepository


class ConversationRepository(BaseRepository):
    """Database access for conversation records."""

    def __init__(self):
        super().__init__("conversations")

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
        channel: str | None = None,
        customer_id: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        filters = {"tenant_id": tenant_id}
        if status:
            filters["status"] = status
        if channel:
            filters["channel"] = channel
        if customer_id:
            filters["customer_id"] = customer_id

        return await self.list_with_pagination(filters=filters, page=page, page_size=page_size)

    async def list_by_customer(self, customer_id: str) -> list[dict]:
        result = (
            self.table.select("*")
            .eq("customer_id", customer_id)
            .order("created_at", desc=True)
            .execute()
        )
        return result.data or []
