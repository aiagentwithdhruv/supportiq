import logging
from enum import Enum
from typing import Any

from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import Settings, get_settings

logger = logging.getLogger("app.core.security")


class Role(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"
    VIEWER = "viewer"
    API = "api"


class CurrentUser(BaseModel):
    id: str          # app user ID (from users table)
    auth_id: str     # Supabase auth user ID
    email: str
    role: Role
    tenant_id: str


_MOCK_USER = CurrentUser(
    id="00000000-0000-0000-0000-000000000010",
    auth_id="mock-auth-id",
    email="admin@supportiq.demo",
    role=Role.ADMIN,
    tenant_id="00000000-0000-0000-0000-000000000001",
)


async def get_current_user(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> CurrentUser:
    """Extract and verify the current user from the Authorization header.

    Supabase JWTs contain:
    - sub: auth user ID
    - email: user email
    - role: "authenticated" (Supabase default)

    We decode the JWT, then look up the app user record to get the
    app-level role and tenant_id.
    """
    if not settings.JWT_SECRET:
        return _MOCK_USER

    auth_header: str | None = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "MISSING_TOKEN", "message": "Authorization header missing or malformed"},
        )

    token = auth_header.removeprefix("Bearer ")

    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated",
        )
    except JWTError as e:
        logger.warning(f"JWT decode failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_TOKEN", "message": "Token is invalid or expired"},
        )

    auth_user_id = payload.get("sub", "")
    email = payload.get("email", "")

    # Look up app user by auth_user_id to get role and tenant
    from app.repositories.user_repo import UserRepository
    user_repo = UserRepository()
    app_user = await user_repo.get_by_auth_user_id(auth_user_id)

    if app_user:
        return CurrentUser(
            id=app_user["id"],
            auth_id=auth_user_id,
            email=app_user.get("email", email),
            role=Role(app_user.get("role", "viewer")),
            tenant_id=app_user.get("tenant_id", ""),
        )

    # User authenticated in Supabase but no app record — viewer fallback
    return CurrentUser(
        id=auth_user_id,
        auth_id=auth_user_id,
        email=email,
        role=Role.VIEWER,
        tenant_id="",
    )


def require_role(*roles: Role):
    """Dependency factory that enforces role-based access control."""

    async def _check(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "FORBIDDEN",
                    "message": f"Role '{user.role.value}' does not have access. Required: {[r.value for r in roles]}",
                },
            )
        return user

    return _check
