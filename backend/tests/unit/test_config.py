import pytest
from pydantic import ValidationError

from app.core.config import Settings

pytestmark = pytest.mark.unit

BASE_ENVIRONMENT = {
    "APP_ENV": "development",
    "DATABASE_URL": "postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
    "TEST_DATABASE_URL": "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test",
    "JWT_SECRET": "a" * 64,
    "JWT_ALGORITHM": "HS256",
    "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
    "CORS_ALLOWED_ORIGINS": '["http://localhost:5173"]',
    "LOG_LEVEL": "INFO",
}


@pytest.fixture
def configured_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in BASE_ENVIRONMENT.items():
        monkeypatch.setenv(name, value)


def test_loads_canonical_environment_settings(configured_environment: None) -> None:
    settings = Settings(_env_file=None)

    assert settings.app_env == "development"
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.test_database_url.startswith("postgresql+psycopg://")
    assert settings.jwt_secret.get_secret_value() == "a" * 64
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 30
    assert settings.cors_allowed_origins == ["http://localhost:5173"]


def test_rejects_non_hs256_algorithm(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("JWT_ALGORITHM", "HS512")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_rejects_short_signing_secret(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("JWT_SECRET", "too-short")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_rejects_placeholder_production_signing_secret(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET", "replace_with_secure_random_secret")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_rejects_wildcard_production_cors_origins(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", '["*"]')

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_rejects_non_psycopg_database_url(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql://passora_dev:dev_password@localhost:5432/passora"
    )

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
