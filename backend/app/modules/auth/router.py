from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.dependencies import get_app_settings, get_db_session
from app.core.schemas import error_responses
from app.modules.auth.dependencies import Principal, get_current_principal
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


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(409, 422),
)
def register(
    payload: RegisterRequest,
    session: Annotated[Session, Depends(get_db_session)],
) -> User:
    return RegistrationService(session).register(
        name=payload.name,
        email=payload.email,
        password=payload.password,
    )


@router.post("/login", response_model=TokenResponse, responses=error_responses(401, 422))
def login(
    payload: LoginRequest,
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> TokenResponse:
    user = AuthenticationService(session).authenticate(
        email=payload.email, password=payload.password
    )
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
