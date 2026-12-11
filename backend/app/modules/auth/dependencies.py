from dataclasses import dataclass
from datetime import datetime
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.dependencies import get_app_settings
from app.modules.auth.exceptions import (
    AuthenticationRequired,
    Forbidden,
    InvalidToken,
    TokenExpired,
)
from app.modules.auth.models import UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.tokens import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    """Immutable identity resolved for the current request."""

    id: UUID
    name: str
    email: str
    role: UserRole
    created_at: datetime


def subject_from_token(token: str, settings: Settings) -> UUID:
    """Validate the token and return its user subject as a UUID."""
    try:
        claims = decode_access_token(token, settings)
    except jwt.ExpiredSignatureError as error:
        raise TokenExpired from error
    except jwt.InvalidTokenError as error:
        raise InvalidToken from error
    try:
        return UUID(str(claims["sub"]))
    except (KeyError, ValueError) as error:
        raise InvalidToken from error


def get_current_principal(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> Principal:
    """Resolve the authenticated account and its current role from persistence.

    Identity resolution uses a short-lived session that is closed before the
    business operation runs, so it never autobegins the request's business
    transaction.
    """
    if credentials is None:
        raise AuthenticationRequired

    subject = subject_from_token(credentials.credentials, settings)
    session_factory: sessionmaker[Session] = request.app.state.session_factory
    with session_factory() as session:
        user = UserRepository(session).get_by_id(subject)
        if user is None:
            raise InvalidToken
        return Principal(
            id=user.id,
            name=user.name,
            email=user.email,
            role=UserRole(user.role),
            created_at=user.created_at,
        )


def require_admin(
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> Principal:
    """Allow only administrators to reach the protected operation."""
    if principal.role != UserRole.ADMIN:
        raise Forbidden
    return principal
