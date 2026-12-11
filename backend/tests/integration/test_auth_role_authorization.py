import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.modules.auth.dependencies import require_admin
from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def create_user(engine: Engine, email: str, role: UserRole) -> None:
    with Session(engine) as session:
        session.add(
            User(
                name="Amit",
                email=email,
                password_hash=hash_password(PASSWORD),
                role=role.value,
            )
        )
        session.commit()


def login(client: TestClient, email: str) -> str:
    response = client.post(
        "/api/auth/login", json={"email": email, "password": PASSWORD}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def add_admin_probe(app: FastAPI) -> None:
    @app.get("/api/admin/probe", dependencies=[Depends(require_admin)])
    def admin_probe() -> dict[str, str]:
        return {"status": "ok"}


def test_user_cannot_access_admin_endpoint(auth_app: FastAPI, test_engine: Engine) -> None:
    create_user(test_engine, "user@example.com", UserRole.USER)
    add_admin_probe(auth_app)

    with TestClient(auth_app) as client:
        token = login(client, "user@example.com")
        response = client.get(
            "/api/admin/probe", headers={"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 403
    error = response.json()["error"]
    assert error["code"] == "FORBIDDEN"
    assert error["message"]


def test_admin_can_access_admin_endpoint(auth_app: FastAPI, test_engine: Engine) -> None:
    create_user(test_engine, "admin@example.com", UserRole.ADMIN)
    add_admin_probe(auth_app)

    with TestClient(auth_app) as client:
        token = login(client, "admin@example.com")
        response = client.get(
            "/api/admin/probe", headers={"Authorization": f"Bearer {token}"}
        )

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
