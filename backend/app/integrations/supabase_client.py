import logging

from app.core.config import get_settings

logger = logging.getLogger("app.integrations.supabase")

_client = None


class _NoopRealtime:
    """Stub to prevent supabase-py crash when realtime is not initialized."""
    def set_auth(self, *a, **kw): pass


def get_supabase_client():
    """Get or create the Supabase client singleton.

    Returns None if Supabase is not configured, allowing the app
    to start without Supabase during development.
    """
    global _client
    if _client is not None:
        return _client

    settings = get_settings()
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        logger.warning("Supabase not configured (SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY missing)")
        return None

    from supabase import create_client

    _client = create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SERVICE_ROLE_KEY,
    )

    # Prevent crash when realtime is not initialized (supabase-py bug)
    if _client.realtime is None:
        _client.realtime = _NoopRealtime()

    return _client
