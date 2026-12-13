from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.dependencies import get_app_settings, get_db_session
from app.core.rate_limit import FixedWindowRateLimiter
from app.core.schemas import error_responses
from app.modules.auth.dependencies import Principal, get_current_principal
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.models import User
from app.modules.auth.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.modules.auth.service import AuthenticationService, RegistrationService
from app.modules.auth.tokens import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request, settings: Settings) -> str:
    """Resolve the client address; forwarded headers are trusted only when configured."""
    if settings.trust_forwarded_client_ip:
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()[:64]
    return request.client.host if request.client else "unknown"


def _limiter(request: Request) -> FixedWindowRateLimiter:
    limiter: FixedWindowRateLimiter = request.app.state.auth_rate_limiter
    return limiter


def _raise_rate_limit(retry_after: int) -> None:
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="Too many requests.",
        headers={"Retry-After": str(retry_after)},
    )


def _enforce_limit(
    request: Request,
    settings: Settings,
    scope: str,
    *,
    limit: int,
    window_seconds: int,
    identity: str = "",
) -> None:
    if not settings.rate_limit_enabled:
        return
    key = (scope, _client_ip(request, settings), identity)
    retry_after = _limiter(request).hit(key, limit=limit, window_seconds=window_seconds)
    if retry_after is not None:
        _raise_rate_limit(retry_after)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(409, 422),
)
def register(
    payload: RegisterRequest,
    request: Request,
    session: Annotated[Session, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> User:
    _enforce_limit(
        request,
        settings,
        "register",
        limit=settings.rate_limit_register_requests,
        window_seconds=settings.rate_limit_register_window_seconds,
    )
    return RegistrationService(session).register(
        name=payload.name,
        email=payload.email,
        password=payload.password,
    )


@router.post("/login", response_model=TokenResponse, responses=error_responses(401, 422))
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> TokenResponse:
    _enforce_limit(
        request,
        settings,
        "login",
        limit=settings.rate_limit_login_requests,
        window_seconds=settings.rate_limit_login_window_seconds,
    )
    identity = payload.email.strip().lower()
    identity_key = ("login-identity", _client_ip(request, settings), identity)
    if settings.rate_limit_enabled:
        retry_after = _limiter(request).retry_after(
            identity_key,
            limit=settings.rate_limit_login_identity_requests,
            window_seconds=settings.rate_limit_login_identity_window_seconds,
        )
        if retry_after is not None:
            _raise_rate_limit(retry_after)
    try:
        user = AuthenticationService(session).authenticate(
            email=payload.email, password=payload.password
        )
    except InvalidCredentials:
        if settings.rate_limit_enabled:
            retry_after = _limiter(request).hit(
                identity_key,
                limit=settings.rate_limit_login_identity_requests,
                window_seconds=settings.rate_limit_login_identity_window_seconds,
            )
            if retry_after is not None:
                _raise_rate_limit(retry_after)
        raise
    response.headers["Cache-Control"] = "no-store"
    return TokenResponse(
        access_token=create_access_token(user.id, settings),
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse, responses=error_responses(401))
def current_user(
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> UserResponse:
    return UserResponse(
        id=principal.id,
        name=principal.name,
        email=principal.email,
        role=principal.role,
        created_at=principal.created_at,
    )
