import os
from functools import lru_cache
from typing import Any, Literal

from pydantic import SecretStr, ValidationInfo, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.safety import is_local_database

PLACEHOLDER_SECRET_PREFIX = "replace_"
LOCAL_ENV_FILES = ("../.env", ".env")
PRODUCTION_ENV_FILES = ("../.env.production", ".env.production")


def selected_app_env() -> str:
    """Return the explicitly selected process environment, never a value from an env file."""
    return os.environ.get("APP_ENV", "development").strip().lower()


def settings_env_files(app_env: str | None = None) -> tuple[str, str]:
    """Select configuration files so production settings never load implicitly."""
    environment = (app_env or selected_app_env()).strip().lower()
    return PRODUCTION_ENV_FILES if environment == "production" else LOCAL_ENV_FILES


class Settings(BaseSettings):
    """Validated backend configuration loaded from the environment."""

    model_config = SettingsConfigDict(
        env_file=settings_env_files(),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: Literal["development", "test", "production"] = "development"
    neon_branch_id: str | None = None
    database_url: str
    database_url_unpooled: str | None = None
    test_database_url: str | None = None
    aws_access_key_id: SecretStr | None = None
    aws_secret_access_key: SecretStr | None = None
    aws_endpoint_url_s3: str | None = None
    aws_region: str | None = None
    jwt_secret: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = 30
    cors_allowed_origins: list[str] = []
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    structured_logging: bool = True
    request_id_enabled: bool = True
    rate_limit_enabled: bool = True
    rate_limit_max_keys: int = 10_000
    rate_limit_register_requests: int = 5
    rate_limit_register_window_seconds: int = 900
    rate_limit_login_requests: int = 10
    rate_limit_login_window_seconds: int = 300
    rate_limit_login_identity_requests: int = 5
    rate_limit_login_identity_window_seconds: int = 300
    trust_forwarded_client_ip: bool = False

    def __init__(self, **values: Any) -> None:
        explicit_app_env = "app_env" in values
        super().__init__(**values)
        if (
            self.app_env == "production"
            and not explicit_app_env
            and selected_app_env() != "production"
        ):
            raise ValueError(
                "APP_ENV=production must be set in the process environment "
                "so that .env.production is loaded explicitly"
            )

    @field_validator("database_url", "database_url_unpooled", "test_database_url", mode="before")
    @classmethod
    def use_psycopg_for_neon(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value and value.startswith("postgresql://") and info.data.get("neon_branch_id"):
            return "postgresql+psycopg://" + value.removeprefix("postgresql://")
        return value

    @field_validator("database_url", "database_url_unpooled", "test_database_url")
    @classmethod
    def require_psycopg_driver(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith("postgresql+psycopg://"):
            raise ValueError("database URLs must use the psycopg 3 driver")
        return value

    @field_validator("jwt_secret")
    @classmethod
    def require_sufficient_secret_length(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 characters")
        return value

    @field_validator("access_token_expire_minutes")
    @classmethod
    def require_positive_token_lifetime(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be positive")
        return value

    @field_validator(
        "rate_limit_max_keys",
        "rate_limit_register_requests",
        "rate_limit_register_window_seconds",
        "rate_limit_login_requests",
        "rate_limit_login_window_seconds",
        "rate_limit_login_identity_requests",
        "rate_limit_login_identity_window_seconds",
    )
    @classmethod
    def require_positive_rate_limits(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("rate limit settings must be positive")
        return value

    @model_validator(mode="after")
    def reject_insecure_production_settings(self) -> "Settings":
        if self.app_env == "test" and not self.test_database_url:
            raise ValueError("test environment requires TEST_DATABASE_URL")
        if self.app_env == "production":
            secret = self.jwt_secret.get_secret_value()
            if secret.startswith(PLACEHOLDER_SECRET_PREFIX):
                raise ValueError("production JWT_SECRET must not use a placeholder value")
            if any("*" in origin for origin in self.cors_allowed_origins):
                raise ValueError("production CORS origins must be explicit")
        return self

    @model_validator(mode="after")
    def require_local_databases_outside_production(self) -> "Settings":
        if self.app_env == "production":
            return self
        targets = (
            ("DATABASE_URL", self.database_url),
            ("TEST_DATABASE_URL", self.test_database_url),
        )
        for name, value in targets:
            if value and not is_local_database(value):
                raise ValueError(f"{name} must target a local database unless APP_ENV=production")
        return self


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide validated settings instance."""
    return Settings()
