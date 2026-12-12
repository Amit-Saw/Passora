from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import Settings, settings_env_files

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
    assert settings.test_database_url is not None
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


def test_accepts_neon_urls_with_psycopg_on_linked_branch(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("NEON_BRANCH_ID", "br-production")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://owner:secret@ep-pooler.us-east-2.aws.neon.tech/neondb?sslmode=require",
    )
    monkeypatch.setenv(
        "DATABASE_URL_UNPOOLED",
        "postgresql://owner:secret@ep.us-east-2.aws.neon.tech/neondb?sslmode=require",
    )

    settings = Settings(_env_file=None)

    assert settings.database_url.startswith("postgresql+psycopg://owner:secret@ep-pooler")
    assert settings.database_url_unpooled is not None
    assert settings.database_url_unpooled.startswith("postgresql+psycopg://owner:secret@ep.")
    assert "sslmode=require" in settings.database_url_unpooled


def test_production_does_not_require_a_test_database_url(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("TEST_DATABASE_URL")

    settings = Settings(_env_file=None)

    assert settings.test_database_url is None


def test_production_uses_a_dedicated_environment_file() -> None:
    assert settings_env_files("production") == ("../.env.production", ".env.production")
    assert "production" not in " ".join(settings_env_files("development"))
    assert "production" not in " ".join(settings_env_files("test"))


def test_rejects_remote_application_database_outside_production(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://owner:secret@production.invalid/neondb",
    )

    with pytest.raises(ValidationError, match="local"):
        Settings(_env_file=None)


def test_rejects_remote_test_database_outside_production(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql+psycopg://owner:secret@production.invalid/neondb",
    )

    with pytest.raises(ValidationError, match="local"):
        Settings(_env_file=None)


def test_production_accepts_remote_application_database(
    configured_environment: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://owner:secret@production.invalid/neondb",
    )
    monkeypatch.delenv("TEST_DATABASE_URL")

    settings = Settings(_env_file=None)

    assert settings.database_url.endswith("@production.invalid/neondb")


def test_rejects_implicit_production_settings_from_an_env_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "APP_ENV=production",
                "DATABASE_URL=postgresql+psycopg://owner:secret@production.invalid/neondb",
                f"JWT_SECRET={'b' * 64}",
                'CORS_ALLOWED_ORIGINS=["https://passora.example"]',
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="process environment"):
        Settings(_env_file=env_file)
