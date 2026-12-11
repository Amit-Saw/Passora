import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

pytestmark = pytest.mark.unit


def make_settings() -> Settings:
    return Settings(
        _env_file=None,
        app_env="test",
        database_url="postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
        test_database_url=(
            "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test"
        ),
        jwt_secret="b" * 64,
        jwt_algorithm="HS256",
        access_token_expire_minutes=30,
        cors_allowed_origins=["http://localhost:5173"],
    )


def test_create_app_returns_configured_fastapi_application() -> None:
    application = create_app(make_settings())

    assert isinstance(application, FastAPI)
    assert application.title == "Passora API"


def test_application_exposes_openapi_document() -> None:
    application = create_app(make_settings())

    with TestClient(application) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Passora API"


def test_application_allows_configured_cors_origin() -> None:
    application = create_app(make_settings())

    with TestClient(application) as client:
        response = client.options(
            "/openapi.json",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
