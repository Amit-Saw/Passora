from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from app.core.config import Settings
from app.modules.auth.tokens import TOKEN_AUDIENCE, TOKEN_ISSUER

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def make_token(
    settings: Settings,
    *,
    secret: str | None = None,
    algorithm: str = "HS256",
    lifetime: timedelta = timedelta(minutes=30),
) -> str:
    issued_at = datetime.now(UTC)
    claims = {
        "sub": str(uuid4()),
        "iat": issued_at,
        "exp": issued_at + lifetime,
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
    }
    key = settings.jwt_secret.get_secret_value() if secret is None else secret
    return jwt.encode(claims, key, algorithm=algorithm)


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def register_and_login(
    client: TestClient, email: str = "user@example.com"
) -> tuple[dict[str, str], str]:
    registration = client.post(
        "/api/auth/register",
        json={"name": "Amit", "email": email, "password": PASSWORD},
    )
    assert registration.status_code == 201
    login = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    assert login.status_code == 200
    return registration.json(), login.json()["access_token"]


def test_protected_endpoint_rejects_missing_token(auth_client: TestClient) -> None:
    response = auth_client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    error = response.json()["error"]
    assert error["code"] == "AUTHENTICATION_REQUIRED"
    assert error["message"]


def test_current_account_and_role_are_resolved(
    auth_client: TestClient, test_engine: Engine
) -> None:
    user, token = register_and_login(auth_client)
    headers = {"Authorization": f"Bearer {token}"}

    response = auth_client.get("/api/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json() == user
    assert "password_hash" not in response.json()

    with test_engine.begin() as connection:
        connection.execute(
            text("UPDATE users SET role = 'ADMIN' WHERE id = :id"), {"id": user["id"]}
        )

    refreshed = auth_client.get("/api/auth/me", headers=headers)

    assert refreshed.status_code == 200
    assert refreshed.json()["role"] == "ADMIN"


def assert_token_error(response: Response, code: str) -> None:
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json()["error"]["code"] == code


def test_invalid_signature_is_rejected(
    auth_client: TestClient, integration_settings: Settings
) -> None:
    token = make_token(integration_settings, secret="w" * 64)

    response = auth_client.get("/api/auth/me", headers=bearer(token))

    assert_token_error(response, "INVALID_TOKEN")


def test_expired_token_is_rejected(
    auth_client: TestClient, integration_settings: Settings
) -> None:
    token = make_token(integration_settings, lifetime=timedelta(minutes=-1))

    response = auth_client.get("/api/auth/me", headers=bearer(token))

    assert_token_error(response, "TOKEN_EXPIRED")


@pytest.mark.parametrize("algorithm", ["HS512", "none"])
def test_unsupported_token_algorithm_is_rejected(
    auth_client: TestClient, integration_settings: Settings, algorithm: str
) -> None:
    token = make_token(
        integration_settings,
        secret="" if algorithm == "none" else None,
        algorithm=algorithm,
    )

    response = auth_client.get("/api/auth/me", headers=bearer(token))

    assert_token_error(response, "INVALID_TOKEN")
