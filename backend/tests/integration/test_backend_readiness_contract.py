import pytest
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
