import logging

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, UnauthorizedError, ValidationError
from app.integrations.supabase_client import get_supabase_client
from app.repositories.user_repo import UserRepository

logger = logging.getLogger("app.services.auth")

DEFAULT_TENANT_ID = "00000000-0000-0000-0000-000000000001"

user_repo = UserRepository()


def _get_auth_client():
    """Create a separate Supabase client for auth operations.

    We use a separate client to prevent sign_in/sign_up from
    modifying the service-role singleton's auth state.
    """
    from supabase import create_client
    settings = get_settings()
    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
    if client.realtime is None:
        class _Noop:
            def set_auth(self, *a, **kw): pass
        client.realtime = _Noop()
    return client


async def signup(email: str, password: str, full_name: str, role: str = "viewer") -> dict:
    """Register a new user via Supabase Auth, then create app user record."""
    auth_client = _get_auth_client()

    # Create auth user in Supabase
    try:
        auth_response = auth_client.auth.sign_up({"email": email, "password": password})
    except Exception as e:
        logger.error(f"Supabase auth signup failed: {e}")
        raise ValidationError(f"Failed to create auth user: {e}")

    if not auth_response.user:
        raise ValidationError("Failed to create auth user. Email may already be registered.")

    auth_user_id = auth_response.user.id

    # Create app user linked to auth user
    app_user = await user_repo.create({
        "auth_user_id": auth_user_id,
        "tenant_id": DEFAULT_TENANT_ID,
        "email": email,
        "display_name": full_name,
        "role": role,
    })

    # Session may be None if email confirmation is required
    session = auth_response.session
    return {
        "user": app_user,
        "session": {
            "access_token": session.access_token if session else "",
            "refresh_token": session.refresh_token if session else "",
            "expires_in": session.expires_in if session else 0,
        },
        "email_confirmation_required": session is None,
    }


async def login(email: str, password: str) -> dict:
    """Authenticate user via Supabase Auth and return tokens."""
    auth_client = _get_auth_client()

    try:
        auth_response = auth_client.auth.sign_in_with_password({"email": email, "password": password})
    except Exception as e:
        logger.warning(f"Login failed for {email}: {e}")
        raise UnauthorizedError("Invalid email or password")

    if not auth_response.user or not auth_response.session:
        raise UnauthorizedError("Invalid email or password")

    # Fetch app user record
    app_user = await user_repo.get_by_auth_user_id(auth_response.user.id)
    if not app_user:
        raise NotFoundError("User profile not found. Please contact support.")

    return {
        "user": app_user,
        "session": {
            "access_token": auth_response.session.access_token,
            "refresh_token": auth_response.session.refresh_token,
            "expires_in": auth_response.session.expires_in,
        },
    }


async def refresh_token(refresh_token: str) -> dict:
    """Refresh an expired access token."""
    auth_client = _get_auth_client()

    try:
        auth_response = auth_client.auth.refresh_session(refresh_token)
    except Exception as e:
        logger.warning(f"Token refresh failed: {e}")
        raise UnauthorizedError("Invalid or expired refresh token")

    if not auth_response.session:
        raise UnauthorizedError("Failed to refresh session")

    return {
        "access_token": auth_response.session.access_token,
        "refresh_token": auth_response.session.refresh_token,
        "expires_in": auth_response.session.expires_in,
    }


async def get_user_profile(auth_user_id: str) -> dict | None:
    """Get app user profile by Supabase auth user ID."""
    return await user_repo.get_by_auth_user_id(auth_user_id)
