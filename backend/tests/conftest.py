from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine

from app.core.config import Settings


@pytest.fixture
def integration_settings() -> Settings:
    """Load the local integration configuration from the ignored repository .env."""
    return Settings(_env_file=("../.env", ".env"))


@pytest.fixture
def test_engine(integration_settings: Settings) -> Iterator[Engine]:
    engine = create_engine(integration_settings.test_database_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()
