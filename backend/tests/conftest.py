from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.safety import require_disposable_test_database
from app.main import create_app
from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password
from app.modules.events.models import Event

BACKEND_ROOT = Path(__file__).resolve().parents[1]
ADMIN_EMAIL = "admin@example.com"
USER_EMAIL = "user@example.com"
ADMIN_PASSWORD = "correct horse battery staple"


@pytest.fixture(scope="session")
def integration_settings() -> Settings:
    """Load local integration configuration and refuse any non-disposable target."""
    settings = Settings(_env_file=("../.env", ".env"))
    if settings.test_database_url is None:
        raise RuntimeError("TEST_DATABASE_URL must be configured for integration tests")
    # Pytest is the test context; the guard still verifies the URL is local and named for tests.
    require_disposable_test_database(settings.test_database_url, "test")
    return settings


@pytest.fixture(scope="session")
def migrated_test_database(integration_settings: Settings) -> None:
    """Apply the incremental migrations to the disposable test database."""
    config = Config()
    config.set_main_option("script_location", str(BACKEND_ROOT / "migrations"))
    config.attributes["database_url"] = integration_settings.test_database_url
    command.upgrade(config, "head")


@pytest.fixture
def test_engine(integration_settings: Settings, migrated_test_database: None) -> Iterator[Engine]:
    test_database_url = integration_settings.test_database_url
    assert test_database_url is not None
    engine = create_engine(test_database_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def clean_users(test_engine: Engine, migrated_test_database: None) -> Iterator[None]:
    """Isolate each test from users persisted by another test."""
    with test_engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE bookings, users"))
    try:
        yield
    finally:
        with test_engine.begin() as connection:
            connection.execute(text("TRUNCATE TABLE bookings, users"))


@pytest.fixture
def clean_events(test_engine: Engine, migrated_test_database: None) -> Iterator[None]:
    """Isolate each test from events persisted by another test."""
    with test_engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE bookings, events"))
    try:
        yield
    finally:
        with test_engine.begin() as connection:
            connection.execute(text("TRUNCATE TABLE bookings, events"))


@pytest.fixture
def db_session(test_engine: Engine, clean_users: None) -> Iterator[Session]:
    with Session(test_engine, autoflush=False, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def auth_app(integration_settings: Settings, clean_users: None) -> Iterator[FastAPI]:
    test_settings = integration_settings.model_copy(
        update={
            "database_url": integration_settings.test_database_url,
            # The suite exercises rate-limit behaviour explicitly in
            # test_operational_enhancements.py; global counters would otherwise
            # accumulate across hundreds of fixture registrations.
            "rate_limit_enabled": False,
            "structured_logging": False,
        }
    )
    application = create_app(test_settings)
    try:
        yield application
    finally:
        application.state.engine.dispose()


@pytest.fixture
def auth_client(auth_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(auth_app) as client:
        yield client


@pytest.fixture
def user_headers(auth_client: TestClient) -> dict[str, str]:
    """Register a customer account and return its bearer headers."""
    registration = auth_client.post(
        "/api/auth/register",
        json={"name": "Amit", "email": USER_EMAIL, "password": ADMIN_PASSWORD},
    )
    assert registration.status_code == 201
    response = auth_client.post(
        "/api/auth/login", json={"email": USER_EMAIL, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def create_event_record(test_engine: Engine, clean_events: None) -> Callable[..., Event]:
    """Persist an event directly so tests can control lifecycle and inventory."""

    def _create(**overrides: Any) -> Event:
        values: dict[str, Any] = {
            "event_code": f"EVT-{uuid4().hex[:10].upper()}",
            "name": "Winter Music Festival",
            "venue": "City Convention Centre",
            "category": "CONCERT",
            "starts_at": datetime.now(UTC) + timedelta(days=30),
            "ticket_price": Decimal("499.99"),
            "total_capacity": 100,
            "available_seats": 100,
        }
        values.update(overrides)
        with Session(test_engine, expire_on_commit=False) as session:
            event = Event(**values)
            session.add(event)
            session.commit()
            return event

    return _create


@pytest.fixture
def admin_headers(auth_client: TestClient, test_engine: Engine) -> dict[str, str]:
    """Provision an administrator directly and return its bearer headers."""
    with Session(test_engine) as session:
        session.add(
            User(
                name="Admin",
                email=ADMIN_EMAIL,
                password_hash=hash_password(ADMIN_PASSWORD),
                role=UserRole.ADMIN.value,
            )
        )
        session.commit()
    response = auth_client.post(
        "/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
