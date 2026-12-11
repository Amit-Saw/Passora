import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def registration_payload(email: str) -> dict[str, str]:
    return {"name": "Amit", "email": email, "password": PASSWORD}


def count_users(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM users")).scalar_one())


def test_duplicate_normalized_email_is_rejected(
    auth_client: TestClient, test_engine: Engine
) -> None:
    first = auth_client.post(
        "/api/auth/register", json=registration_payload("User@Example.COM")
    )
    assert first.status_code == 201
    assert first.json()["email"] == "user@example.com"

    duplicate = auth_client.post(
        "/api/auth/register", json=registration_payload("  user@example.com  ")
    )

    assert duplicate.status_code == 409
    error = duplicate.json()["error"]
    assert error["code"] == "EMAIL_ALREADY_EXISTS"
    assert error["message"]
    assert count_users(test_engine) == 1
