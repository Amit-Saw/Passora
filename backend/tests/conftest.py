from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.main import create_app
from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password

BACKEND_ROOT = Path(__file__).resolve().parents[1]
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "correct horse battery staple"


@pytest.fixture(scope="session")
def integration_settings() -> Settings:
    """Load the local integration configuration from the ignored repository .env."""
    return Settings(_env_file=("../.env", ".env"))


@pytest.fixture(scope="session")
def migrated_test_database(integration_settings: Settings) -> None:
    """Apply the incremental migrations to the disposable test database."""
    config = Config()
    config.set_main_option("script_location", str(BACKEND_ROOT / "migrations"))
    config.attributes["database_url"] = integration_settings.test_database_url
    command.upgrade(config, "head")


@pytest.fixture
def test_engine(integration_settings: Settings, migrated_test_database: None) -> Iterator[Engine]:
    engine = create_engine(integration_settings.test_database_url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def clean_users(test_engine: Engine, migrated_test_database: None) -> Iterator[None]:
    """Isolate each test from users persisted by another test."""
    with test_engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE users"))
    try:
        yield
    finally:
        with test_engine.begin() as connection:
            connection.execute(text("TRUNCATE TABLE users"))


@pytest.fixture
def clean_events(test_engine: Engine, migrated_test_database: None) -> Iterator[None]:
    """Isolate each test from events persisted by another test."""
    with test_engine.begin() as connection:
        connection.execute(text("TRUNCATE TABLE events"))
    try:
        yield
    finally:
        with test_engine.begin() as connection:
            connection.execute(text("TRUNCATE TABLE events"))


@pytest.fixture
def db_session(test_engine: Engine, clean_users: None) -> Iterator[Session]:
    with Session(test_engine, autoflush=False, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def auth_app(integration_settings: Settings, clean_users: None) -> Iterator[FastAPI]:
    test_settings = integration_settings.model_copy(
        update={"database_url": integration_settings.test_database_url}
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
