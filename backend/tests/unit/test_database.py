from typing import Literal

import pytest

from app.core.config import Settings
from app.core.database import (
    create_engine_from_settings,
    create_session_factory,
    migration_database_url,
)

pytestmark = pytest.mark.unit


def make_settings(
    *,
    app_env: Literal["development", "test", "production"] = "test",
    database_url: str = "postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
    database_url_unpooled: str | None = None,
    test_database_url: str | None = (
        "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test"
    ),
) -> Settings:
    return Settings(
        _env_file=None,
        app_env=app_env,
        database_url=database_url,
        database_url_unpooled=database_url_unpooled,
        test_database_url=test_database_url,
        jwt_secret="c" * 64,
        jwt_algorithm="HS256",
        access_token_expire_minutes=30,
        cors_allowed_origins=["http://localhost:5173"],
    )


def test_session_factory_uses_approved_session_options() -> None:
    engine = create_engine_from_settings(make_settings())
    session_factory = create_session_factory(engine)

    try:
        with session_factory() as session:
            assert session.autoflush is False
            assert session.expire_on_commit is False
    finally:
        engine.dispose()


def test_migration_url_uses_test_database_for_test_environment() -> None:
    settings = make_settings(
        database_url="postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
        database_url_unpooled="postgresql+psycopg://owner:secret@ep-direct.neon.tech/neondb",
    )

    assert migration_database_url(settings) == settings.test_database_url


def test_migration_url_prefers_matching_neon_direct_connection() -> None:
    settings = make_settings(
        app_env="production",
        database_url=(
            "postgresql+psycopg://owner:secret@ep-cool-name-pooler.us-east-2.aws.neon.tech/neondb"
        ),
        database_url_unpooled=(
            "postgresql+psycopg://owner:secret@ep-cool-name.us-east-2.aws.neon.tech/neondb"
        ),
    )

    assert migration_database_url(settings) == settings.database_url_unpooled


def test_migration_url_rejects_unrelated_direct_connection() -> None:
    settings = make_settings(
        app_env="development",
        database_url="postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
        database_url_unpooled=(
            "postgresql+psycopg://owner:secret@ep-cool-name.us-east-2.aws.neon.tech/neondb"
        ),
    )

    assert migration_database_url(settings) == settings.database_url
