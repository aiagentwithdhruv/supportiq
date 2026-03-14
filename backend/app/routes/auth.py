import logging

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    SignupRequest,
)
from app.schemas.common import BaseResponse
from app.services import auth_service

logger = logging.getLogger("app.routes.auth")

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=BaseResponse)
async def signup(body: SignupRequest) -> BaseResponse:
    """Register a new user via Supabase Auth."""
    result = await auth_service.signup(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
        role=body.role,
    )

    if result.get("email_confirmation_required"):
        return BaseResponse(
            message="Account created. Please check your email to confirm your account.",
            data={
                "user": result["user"],
                "email_confirmation_required": True,
            },
        )

    return BaseResponse(
        message="User created successfully",
        data={
            "user": result["user"],
            "access_token": result["session"]["access_token"],
            "refresh_token": result["session"]["refresh_token"],
            "expires_in": result["session"]["expires_in"],
        },
    )


@router.post("/login", response_model=BaseResponse)
async def login(body: LoginRequest) -> BaseResponse:
    """Authenticate user and return JWT tokens."""
    result = await auth_service.login(email=body.email, password=body.password)
    return BaseResponse(
        data={
            "user": result["user"],
            "access_token": result["session"]["access_token"],
            "refresh_token": result["session"]["refresh_token"],
            "expires_in": result["session"]["expires_in"],
        },
    )


@router.post("/refresh", response_model=BaseResponse)
async def refresh(body: RefreshRequest) -> BaseResponse:
    """Refresh an expired access token."""
    result = await auth_service.refresh_token(body.refresh_token)
    return BaseResponse(
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "expires_in": result["expires_in"],
        },
    )


@router.get("/me", response_model=BaseResponse)
async def me(user: CurrentUser = Depends(get_current_user)) -> BaseResponse:
    """Get current user profile."""
    return BaseResponse(
        data={
            "id": user.id,
            "email": user.email,
            "role": user.role.value,
            "tenant_id": user.tenant_id,
        },
    )
