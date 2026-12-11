import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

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
    response = auth_client.get(
        "/api/events", headers={"Origin": "http://localhost:5173"}
    )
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
        response = client.get(
            "/api/probe/failure", headers={"Origin": "http://localhost:5173"}
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "sensitive" not in response.text
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
