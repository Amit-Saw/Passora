"""Prepare the disposable PostgreSQL database used by the Playwright E2E suite.

Test infrastructure only. The target database must be a loopback server and is
recreated from scratch on every run; this script refuses anything that could be
production.
"""

import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.engine import URL, make_url  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.core.config import Settings  # noqa: E402
from app.modules.auth.service import AdminProvisioningService  # noqa: E402
from app.modules.events.models import Event  # noqa: E402

E2E_DATABASE_NAME = "passora_e2e"
E2E_ADMIN_EMAIL = "admin@e2e.passora.test"
E2E_ADMIN_PASSWORD = "e2e-admin-password-15chars"
LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}


def resolve_e2e_database_url(settings: Settings) -> URL:
    """Derive the E2E database URL from explicit configuration or the test URL."""
    raw = os.environ.get("E2E_DATABASE_URL") or settings.test_database_url or settings.database_url
    url = make_url(raw)
    if url.get_backend_name() != "postgresql":
        raise ValueError("E2E database must be PostgreSQL.")
    if url.host not in LOOPBACK_HOSTS:
        raise ValueError("E2E database must be on a loopback host; refusing remote targets.")
    return url.set(database=E2E_DATABASE_NAME)


def recreate_database(server_url: URL) -> None:
    admin_engine = create_engine(server_url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin_engine.connect() as connection:
            connection.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = :name AND pid <> pg_backend_pid()"
                ),
                {"name": E2E_DATABASE_NAME},
            )
            connection.execute(text(f'DROP DATABASE IF EXISTS "{E2E_DATABASE_NAME}"'))
            connection.execute(text(f'CREATE DATABASE "{E2E_DATABASE_NAME}"'))
    finally:
        admin_engine.dispose()


def migrate(database_url: URL) -> None:
    environment = os.environ.copy()
    environment["DATABASE_URL"] = database_url.render_as_string(hide_password=False)
    environment["APP_ENV"] = "development"
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_DIR,
        env=environment,
        check=True,
    )


def seed_fixtures(database_url: URL) -> None:
    engine = create_engine(database_url)
    try:
        session_factory = sessionmaker(bind=engine)
        with session_factory() as session:
            AdminProvisioningService(session).provision(
                name="E2E Administrator",
                email=E2E_ADMIN_EMAIL,
                password=E2E_ADMIN_PASSWORD,
            )
            starts_at = datetime.now(UTC) + timedelta(days=30)
            fixtures = (
                {
                    "event_code": "E2E-CUSTOMER",
                    "name": "E2E Customer Journey Event",
                    "venue": "E2E Test Hall",
                    "category": "CONCERT",
                    "starts_at": starts_at,
                    "ticket_price": Decimal("250.00"),
                    "total_capacity": 5,
                    "available_seats": 5,
                    "description": "Deterministic fixture for the customer booking journey.",
                },
                {
                    "event_code": "E2E-CONFLICT",
                    "name": "E2E Inventory Conflict Event",
                    "venue": "E2E Conflict Arena",
                    "category": "THEATRE",
                    "starts_at": starts_at,
                    "ticket_price": Decimal("100.00"),
                    "total_capacity": 1,
                    "available_seats": 1,
                    "description": "Single-seat fixture for the inventory conflict journey.",
                },
                {
                    "event_code": "E2E-A11Y",
                    "name": "E2E Accessibility Journey Event",
                    "venue": "E2E Accessible Hall",
                    "category": "CONFERENCE",
                    "starts_at": starts_at,
                    "ticket_price": Decimal("150.00"),
                    "total_capacity": 5,
                    "available_seats": 5,
                    "description": "Fixture for the automated accessibility checks.",
                },
            )
            for fixture in fixtures:
                session.add(Event(**fixture, is_demo=False))
            session.commit()
    finally:
        engine.dispose()


def main() -> int:
    settings = Settings()
    database_url = resolve_e2e_database_url(settings)
    recreate_database(database_url)
    migrate(database_url)
    seed_fixtures(database_url)
    print(
        f"Prepared {E2E_DATABASE_NAME}: migrations at head, "
        "administrator and fixture events seeded."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
