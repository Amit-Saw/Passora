import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def registration_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Amit",
        "email": "user@example.com",
        "password": PASSWORD,
    }
    payload.update(overrides)
    return payload


def count_users(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM users")).scalar_one())


def assert_validation_error(response: Response) -> None:
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["message"]
    fields = error["details"]["fields"]
    assert fields
    assert all(set(field) == {"field", "message"} for field in fields)


@pytest.mark.parametrize("length", [14, 129])
def test_invalid_password_length_is_rejected(
    auth_client: TestClient, test_engine: Engine, length: int
) -> None:
    response = auth_client.post(
        "/api/auth/register", json=registration_payload(password="a" * length)
    )

    assert_validation_error(response)
    assert count_users(test_engine) == 0


def test_register_request_preserves_password_whitespace(
    auth_client: TestClient,
) -> None:
    password = " " * 14 + "a"

    response = auth_client.post("/api/auth/register", json=registration_payload(password=password))

    assert response.status_code == 201


def test_email_length_applies_after_normalization_for_registration_and_login(
    auth_client: TestClient,
) -> None:
    email = "a" * 64 + "@" + "b" * 63 + "." + "c" * 63 + "." + "d" * 57 + ".com"
    assert len(email) == 254
    padded = f"  {email.upper()}  "

    registered = auth_client.post(
        "/api/auth/register", json=registration_payload(email=padded)
    )
    assert registered.status_code == 201
    assert registered.json()["email"] == email

    login = auth_client.post(
        "/api/auth/login", json={"email": padded, "password": PASSWORD}
    )
    assert login.status_code == 200


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Amit", "email": "user@example.com"},
        {"name": "   ", "email": "user@example.com", "password": PASSWORD},
        {"name": "Amit", "email": "not-an-email", "password": PASSWORD},
        {"name": "A" * 101, "email": "user@example.com", "password": PASSWORD},
    ],
)
def test_missing_or_invalid_fields_are_rejected(
    auth_client: TestClient, test_engine: Engine, payload: dict[str, object]
) -> None:
    response = auth_client.post("/api/auth/register", json=payload)

    assert_validation_error(response)
    assert count_users(test_engine) == 0


def test_registration_cannot_create_admin(auth_client: TestClient, test_engine: Engine) -> None:
    response = auth_client.post("/api/auth/register", json=registration_payload(role="ADMIN"))

    assert_validation_error(response)
    assert count_users(test_engine) == 0
