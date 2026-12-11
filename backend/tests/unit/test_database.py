import pytest

from app.core.config import Settings
from app.core.database import create_engine_from_settings, create_session_factory

pytestmark = pytest.mark.unit


def make_settings() -> Settings:
    return Settings(
        _env_file=None,
        app_env="test",
        database_url="postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
        test_database_url=(
            "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test"
        ),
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
