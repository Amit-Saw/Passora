from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest

from app.core.config import Settings
from app.modules.auth.tokens import (
    TOKEN_AUDIENCE,
    TOKEN_ISSUER,
    create_access_token,
    decode_access_token,
)

pytestmark = pytest.mark.unit


def make_settings(*, minutes: int = 30, secret: str = "s" * 64) -> Settings:
    return Settings(
        _env_file=None,
        app_env="test",
        database_url="postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
        test_database_url=(
            "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test"
        ),
        jwt_secret=secret,
        jwt_algorithm="HS256",
        access_token_expire_minutes=minutes,
        cors_allowed_origins=[],
    )


def test_access_token_contains_required_claims() -> None:
    settings = make_settings()
    subject = uuid4()
    issued_at = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)

    token = create_access_token(subject, settings, now=issued_at)
    claims = decode_access_token(token, settings)

    assert claims["sub"] == str(subject)
    assert claims["iss"] == TOKEN_ISSUER
    assert claims["aud"] == TOKEN_AUDIENCE
    assert claims["iat"] == int(issued_at.timestamp())
    assert claims["exp"] == int((issued_at + timedelta(minutes=30)).timestamp())


def test_access_token_expiry_follows_configured_lifetime() -> None:
    settings = make_settings(minutes=5)

    claims = decode_access_token(create_access_token(uuid4(), settings), settings)

    assert claims["exp"] - claims["iat"] == 300


def test_decode_rejects_expired_token() -> None:
    settings = make_settings()
    expired_at = datetime.now(UTC) - timedelta(minutes=31)

    token = create_access_token(uuid4(), settings, now=expired_at)

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token, settings)


def test_decode_rejects_token_signed_with_another_secret() -> None:
    token = create_access_token(uuid4(), make_settings(secret="a" * 64))

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(token, make_settings(secret="b" * 64))
