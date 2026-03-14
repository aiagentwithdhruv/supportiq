import logging
from typing import Any

from app.integrations.supabase_client import get_supabase_client

logger = logging.getLogger("app.repositories")


class BaseRepository:
    """Base repository with Supabase client access and common query patterns."""

    def __init__(self, table_name: str):
        self.table_name = table_name

    @property
    def client(self):
        client = get_supabase_client()
        if client is None:
            raise ConnectionError("Supabase not configured")
        return client

    @property
    def table(self):
        return self.client.table(self.table_name)

    async def get_by_id(self, record_id: str) -> dict | None:
        result = self.table.select("*").eq("id", record_id).execute()
        return result.data[0] if result.data else None

    async def create(self, data: dict) -> dict | None:
        result = self.table.insert(data).execute()
        return result.data[0] if result.data else None

    async def update(self, record_id: str, updates: dict) -> dict | None:
        result = self.table.update(updates).eq("id", record_id).execute()
        return result.data[0] if result.data else None

    async def delete(self, record_id: str) -> bool:
        result = self.table.delete().eq("id", record_id).execute()
        return bool(result.data)

    async def list_with_pagination(
        self,
        filters: dict[str, Any] | None = None,
        page: int = 1,
        page_size: int = 20,
        order_by: str = "created_at",
        ascending: bool = False,
    ) -> tuple[list[dict], int]:
        query = self.table.select("*", count="exact")

        if filters:
            for key, value in filters.items():
                if value is not None:
                    query = query.eq(key, value)

        offset = (page - 1) * page_size
        query = query.order(order_by, desc=not ascending).range(offset, offset + page_size - 1)

        result = query.execute()
        return result.data or [], result.count or 0
