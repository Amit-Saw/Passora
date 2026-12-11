from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import jwt

from app.core.config import Settings

TOKEN_ISSUER = "passora"
TOKEN_AUDIENCE = "passora-api"
REQUIRED_CLAIMS = ["sub", "iat", "exp", "iss", "aud"]


def create_access_token(subject: UUID, settings: Settings, *, now: datetime | None = None) -> str:
    """Issue a signed access token for the subject with the approved claims."""
    issued_at = now or datetime.now(UTC)
    expires_at = issued_at + timedelta(minutes=settings.access_token_expire_minutes)
    claims = {
        "sub": str(subject),
        "iat": issued_at,
        "exp": expires_at,
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
    }
    return jwt.encode(
        claims,
        settings.jwt_secret.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    """Verify a token against the approved algorithm, issuer, audience, and claims."""
    return jwt.decode(
        token,
        settings.jwt_secret.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        audience=TOKEN_AUDIENCE,
        issuer=TOKEN_ISSUER,
        options={"require": REQUIRED_CLAIMS},
    )
