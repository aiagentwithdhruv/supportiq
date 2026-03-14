from app.repositories.base_repo import BaseRepository


class MessageRepository(BaseRepository):
    """Database access for message records."""

    def __init__(self):
        super().__init__("messages")

    async def list_by_conversation(
        self,
        conversation_id: str,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[dict], int]:
        return await self.list_with_pagination(
            filters={"conversation_id": conversation_id},
            page=page,
            page_size=page_size,
            order_by="created_at",
            ascending=True,
        )

    async def get_latest(self, conversation_id: str, limit: int = 10) -> list[dict]:
        result = (
            self.table.select("*")
            .eq("conversation_id", conversation_id)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return list(reversed(result.data or []))
