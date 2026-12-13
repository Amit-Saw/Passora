import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.rate_limit import FixedWindowRateLimiter

pytestmark = pytest.mark.integration


def test_liveness_is_independent_of_database(
    auth_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("app.core.health.database_is_ready", lambda engine: False)

    live = auth_client.get("/api/health/live")
    assert live.status_code == 200
    assert live.json() == {"status": "ok"}

    ready = auth_client.get("/api/health/ready")
    assert ready.status_code == 503
    assert ready.json()["error"]["code"] == "SERVICE_NOT_READY"
    assert "postgres" not in ready.text.lower()
    assert "password" not in ready.text.lower()


def test_readiness_reports_healthy_database(auth_client: TestClient) -> None:
    response = auth_client.get("/api/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_request_identifier_is_generated_echoed_and_validated(auth_client: TestClient) -> None:
    generated = auth_client.get("/health")
    assert generated.headers.get("X-Request-ID")

    echoed = auth_client.get("/health", headers={"X-Request-ID": "assessment-1234"})
    assert echoed.headers["X-Request-ID"] == "assessment-1234"

    rejected = auth_client.get("/health", headers={"X-Request-ID": "bad value!"})
    assert rejected.headers["X-Request-ID"] != "bad value!"


def test_access_logs_exclude_credentials(
    auth_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        auth_client.post(
            "/api/auth/login",
            json={"email": "user@example.com", "password": "super-secret-password"},
        )

    messages = " ".join(record.getMessage() for record in caplog.records)
    assert "super-secret-password" not in messages
    assert "user@example.com" not in messages


def test_authentication_rate_limit_activates_and_expires(
    auth_app: FastAPI, auth_client: TestClient
) -> None:
    now = [1000.0]
    auth_app.state.auth_rate_limiter = FixedWindowRateLimiter(clock=lambda: now[0])
    auth_app.state.settings = auth_app.state.settings.model_copy(
        update={
            "rate_limit_enabled": True,
            "rate_limit_login_requests": 2,
            "rate_limit_login_window_seconds": 60,
            "rate_limit_login_identity_requests": 100,
        }
    )
    payload = {"email": "nobody@example.com", "password": "wrong-password-123"}

    assert auth_client.post("/api/auth/login", json=payload).status_code == 401
    assert auth_client.post("/api/auth/login", json=payload).status_code == 401

    blocked = auth_client.post("/api/auth/login", json=payload)
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
    assert int(blocked.headers["Retry-After"]) >= 1

    now[0] += 61
    assert auth_client.post("/api/auth/login", json=payload).status_code == 401
