import logging

import redis.asyncio as aioredis

from app.core.config import get_settings

logger = logging.getLogger("app.integrations.redis")

_client: aioredis.Redis | None = None


async def get_redis_client() -> aioredis.Redis | None:
    """Get or create the async Redis client singleton.

    Returns None if Redis is not reachable, allowing the app
    to start without Redis during development.
    """
    global _client
    if _client is not None:
        return _client

    settings = get_settings()
    try:
        _client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        await _client.ping()
        logger.info("Redis connected at %s", settings.REDIS_URL)
        return _client
    except Exception:
        logger.warning("Redis not available at %s, caching disabled", settings.REDIS_URL)
        _client = None
        return None
