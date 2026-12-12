from typing import NoReturn

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

from app.core.health import router

pytestmark = pytest.mark.unit


def make_client(engine: object) -> TestClient:
    application = FastAPI()
    application.state.engine = engine
    application.include_router(router)
    return TestClient(application)


def test_health_reports_ok_when_database_responds() -> None:
    with make_client(create_engine("sqlite://")) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_reports_unavailable_without_leaking_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = create_engine("sqlite://")

    def failing_connect() -> NoReturn:
        raise OperationalError(
            "SELECT 1",
            {},
            RuntimeError("postgresql://owner:secret@db.example.com/neondb"),
        )

    monkeypatch.setattr(engine, "connect", failing_connect)
    with make_client(engine) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert "secret" not in response.text.lower()
    assert "postgres" not in response.text.lower()
    assert "db.example.com" not in response.text
