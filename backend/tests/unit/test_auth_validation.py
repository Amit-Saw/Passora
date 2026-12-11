from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.modules.auth.schemas import RegisterRequest

pytestmark = pytest.mark.unit

VALID_EMAIL = "user@example.com"


def make_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Amit",
        "email": VALID_EMAIL,
        "password": "a" * 15,
    }
    payload.update(overrides)
    return payload


@pytest.mark.parametrize("length", [15, 128])
def test_register_request_accepts_password_at_approved_boundaries(length: int) -> None:
    request = RegisterRequest(**make_payload(password="a" * length))

    assert request.password == "a" * length


@pytest.mark.parametrize("length", [14, 129])
def test_register_request_rejects_password_outside_approved_boundaries(length: int) -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(**make_payload(password="a" * length))


def test_register_request_never_trims_password() -> None:
    password = " " * 15

    request = RegisterRequest(**make_payload(password=password))

    assert request.password == password


@pytest.mark.parametrize(
    "privileged_fields",
    [
        {"role": "ADMIN"},
        {"password_hash": "$argon2id$fake"},
        {"id": str(uuid4())},
        {"created_at": "2026-12-11T00:00:00Z"},
    ],
)
def test_register_request_rejects_client_supplied_privileged_fields(
    privileged_fields: dict[str, str],
) -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(**make_payload(**privileged_fields))


def test_register_request_rejects_blank_name() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(**make_payload(name="   "))


def test_register_request_rejects_invalid_email_format() -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(**make_payload(email="not-an-email"))
