import logging

from app.integrations.supabase_client import get_supabase_client

logger = logging.getLogger("app.repositories.user")


class UserRepository:
    """Database access for user records via Supabase REST API."""

    def _client(self):
        client = get_supabase_client()
        if not client:
            raise ConnectionError("Supabase not configured")
        return client

    async def get_by_id(self, user_id: str) -> dict | None:
        result = self._client().table("users").select("*").eq("id", user_id).execute()
        return result.data[0] if result.data else None

    async def get_by_email(self, email: str) -> dict | None:
        result = self._client().table("users").select("*").eq("email", email).execute()
        return result.data[0] if result.data else None

    async def get_by_auth_user_id(self, auth_user_id: str) -> dict | None:
        result = self._client().table("users").select("*").eq("auth_user_id", auth_user_id).execute()
        return result.data[0] if result.data else None

    async def create(self, data: dict) -> dict:
        result = self._client().table("users").insert(data).execute()
        if not result.data:
            raise ValueError("Failed to create user record")
        return result.data[0]

    async def update(self, user_id: str, updates: dict) -> dict | None:
        result = self._client().table("users").update(updates).eq("id", user_id).execute()
        return result.data[0] if result.data else None
