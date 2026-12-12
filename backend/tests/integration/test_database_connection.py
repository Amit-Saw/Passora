import pytest
from sqlalchemy import Engine, text
from sqlalchemy.engine import make_url

from app.core.config import Settings

pytestmark = pytest.mark.integration


def test_test_database_is_reachable_and_isolated(
    integration_settings: Settings, test_engine: Engine
) -> None:
    test_database_url = integration_settings.test_database_url
    assert test_database_url is not None
    expected_database = make_url(test_database_url).database
    development_database = make_url(integration_settings.database_url).database

    assert expected_database != development_database

    with test_engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1
        assert (
            connection.execute(text("SELECT current_database()")).scalar_one() == expected_database
        )
