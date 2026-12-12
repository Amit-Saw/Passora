from collections.abc import Callable, Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def test_cors_preflight_does_not_enable_cookie_credentials(
    auth_client: TestClient,
) -> None:
    response = auth_client.options(
        "/api/events",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-credentials" not in response.headers


@pytest.mark.parametrize(
    "method, headers",
    [("PATCH", "Authorization"), ("GET", "X-Unapproved-Header")],
)
def test_cors_rejects_unapproved_methods_and_headers(
    auth_client: TestClient, method: str, headers: str
) -> None:
    response = auth_client.options(
        "/api/events",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": headers,
        },
    )

    assert response.status_code == 400


def test_cors_headers_are_present_on_authentication_errors(
    auth_client: TestClient,
) -> None:
    response = auth_client.get("/api/events", headers={"Origin": "http://localhost:5173"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


@pytest.mark.parametrize(
    "method, path, status_code, code",
    [
        ("GET", "/api/no-such-route", 404, "NOT_FOUND"),
        ("PATCH", "/api/events", 405, "METHOD_NOT_ALLOWED"),
    ],
)
def test_unknown_routes_and_methods_follow_standard_error_contract(
    auth_client: TestClient,
    method: str,
    path: str,
    status_code: int,
    code: str,
) -> None:
    response = auth_client.request(method, path)
    assert response.status_code == status_code
    assert response.json()["error"]["code"] == code
    assert response.json()["error"]["message"]


def test_unexpected_failures_are_safe_json_with_cors(auth_app: FastAPI) -> None:
    @auth_app.get("/api/probe/failure")
    def failure_probe() -> None:
        raise RuntimeError("sensitive internal database detail")

    with TestClient(auth_app, raise_server_exceptions=False) as client:
        response = client.get("/api/probe/failure", headers={"Origin": "http://localhost:5173"})

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "sensitive" not in response.text
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_lock_timeout_is_retryable_and_does_not_change_inventory(
    auth_app: FastAPI,
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=2, available_seats=2)

    def short_lock_timeout() -> Iterator[Session]:
        with Session(test_engine, autoflush=False, expire_on_commit=False) as session:
            session.execute(text("SET LOCAL lock_timeout = '100ms'"))
            yield session

    auth_app.dependency_overrides[get_db_session] = short_lock_timeout
    try:
        with Session(test_engine) as blocker:
            blocker.get(Event, event.id, with_for_update=True)
            response = auth_client.post(
                f"/api/events/{event.id}/book",
                json={"tickets": 1},
                headers=user_headers,
            )
    finally:
        auth_app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "TRANSACTION_CONFLICT"
    with test_engine.connect() as connection:
        row = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event.id},
        ).one()
        bookings = connection.execute(
            text("SELECT count(*) FROM bookings WHERE event_id = :id"),
            {"id": event.id},
        ).scalar_one()
    assert row == (2, 2)
    assert bookings == 0


def test_health_endpoint_reports_database_readiness(auth_client: TestClient) -> None:
    response = auth_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "postgres" not in response.text.lower()
    assert "password" not in response.text.lower()
