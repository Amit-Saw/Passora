import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def register_and_login(
    client: TestClient, email: str = "user@example.com"
) -> tuple[dict[str, str], str]:
    registration = client.post(
        "/api/auth/register",
        json={"name": "Amit", "email": email, "password": PASSWORD},
    )
    assert registration.status_code == 201
    login = client.post(
        "/api/auth/login", json={"email": email, "password": PASSWORD}
    )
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
