import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.core.config import Settings
from app.modules.auth.tokens import decode_access_token

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"
INCORRECT_PASSWORD = "incorrect horse battery staple"


def register_user(auth_client: TestClient, email: str = "user@example.com") -> dict[str, str]:
    response = auth_client.post(
        "/api/auth/register",
        json={"name": "Amit", "email": email, "password": PASSWORD},
    )
    assert response.status_code == 201
    return response.json()


def login(auth_client: TestClient, email: str, password: str) -> Response:
    return auth_client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )


def assert_invalid_credentials(response: Response) -> None:
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    error = response.json()["error"]
    assert error["code"] == "INVALID_CREDENTIALS"
    assert error["message"]


def test_valid_login_returns_usable_jwt(
    auth_client: TestClient, integration_settings: Settings
) -> None:
    user = register_user(auth_client)

    response = login(auth_client, " User@Example.COM ", PASSWORD)

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == integration_settings.access_token_expire_minutes * 60
    assert body["user"] == user
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]

    claims = decode_access_token(body["access_token"], integration_settings)
    assert claims["sub"] == user["id"]


def test_incorrect_password_returns_generic_401(auth_client: TestClient) -> None:
    register_user(auth_client)

    response = login(auth_client, "user@example.com", INCORRECT_PASSWORD)

    assert_invalid_credentials(response)


def test_unknown_account_returns_equivalent_401(auth_client: TestClient) -> None:
    register_user(auth_client)

    incorrect_password = login(auth_client, "user@example.com", INCORRECT_PASSWORD)
    unknown_account = login(auth_client, "missing@example.com", PASSWORD)

    assert_invalid_credentials(incorrect_password)
    assert_invalid_credentials(unknown_account)
    assert incorrect_password.json() == unknown_account.json()
