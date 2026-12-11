from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.auth.security import hash_password, verify_password

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def registration_payload() -> dict[str, str]:
    return {
        "name": "Amit",
        "email": "  User@Example.COM ",
        "password": PASSWORD,
    }


def test_valid_registration_persists_one_user(
    auth_client: TestClient, test_engine: Engine
) -> None:
    response = auth_client.post("/api/auth/register", json=registration_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Amit"
    assert body["email"] == "user@example.com"
    assert body["role"] == "USER"
    assert set(body) == {"id", "name", "email", "role", "created_at"}

    with test_engine.connect() as connection:
        rows = connection.execute(text("SELECT name, email, role FROM users")).mappings().all()

    assert len(rows) == 1
    assert rows[0]["name"] == "Amit"
    assert rows[0]["email"] == "user@example.com"
    assert rows[0]["role"] == "USER"


def test_registered_password_is_hashed_and_excluded_from_response(
    auth_client: TestClient, test_engine: Engine
) -> None:
    response = auth_client.post("/api/auth/register", json=registration_payload())

    assert response.status_code == 201
    body = response.json()
    assert "password" not in body
    assert "password_hash" not in body

    with test_engine.connect() as connection:
        stored_hash = connection.execute(text("SELECT password_hash FROM users")).scalar_one()

    assert stored_hash != PASSWORD
    assert stored_hash.startswith("$argon2id$")
    assert verify_password(stored_hash, PASSWORD) is True


def test_duplicate_email_violates_uniqueness(db_session: Session) -> None:
    values = {
        "id": str(uuid4()),
        "name": "Amit",
        "email": "duplicate@example.com",
        "password_hash": hash_password(PASSWORD),
        "role": "USER",
        "created_at": datetime.now(UTC),
    }
    insert_user = text(
        "INSERT INTO users (id, name, email, password_hash, role, created_at) "
        "VALUES (:id, :name, :email, :password_hash, :role, :created_at)"
    )

    db_session.execute(insert_user, values)
    db_session.commit()

    with pytest.raises(IntegrityError):
        db_session.execute(insert_user, values | {"id": str(uuid4())})
        db_session.commit()

    db_session.rollback()
    assert db_session.execute(text("SELECT count(*) FROM users")).scalar_one() == 1
