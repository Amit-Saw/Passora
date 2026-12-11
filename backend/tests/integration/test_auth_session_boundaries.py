from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.modules.auth.dependencies import Principal, get_current_principal
from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def test_authentication_lookup_does_not_autobegin_business_transaction(
    auth_app: FastAPI, test_engine: Engine
) -> None:
    with Session(test_engine) as session:
        session.add(
            User(
                name="Amit",
                email="user@example.com",
                password_hash=hash_password(PASSWORD),
                role=UserRole.USER.value,
            )
        )
        session.commit()

    @auth_app.get("/api/probe/session")
    def session_probe(
        session: Annotated[Session, Depends(get_db_session)],
        principal: Annotated[Principal, Depends(get_current_principal)],
    ) -> dict[str, str | bool]:
        return {"in_transaction": session.in_transaction(), "user_id": str(principal.id)}

    with TestClient(auth_app) as client:
        login = client.post(
            "/api/auth/login", json={"email": "user@example.com", "password": PASSWORD}
        )
        assert login.status_code == 200
        response = client.get(
            "/api/probe/session",
            headers={"Authorization": f"Bearer {login.json()['access_token']}"},
        )

    assert response.status_code == 200
    assert response.json()["in_transaction"] is False
