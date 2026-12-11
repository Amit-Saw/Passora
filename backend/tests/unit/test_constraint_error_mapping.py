from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.auth.exceptions import EmailAlreadyExists
from app.modules.auth.repository import UserRepository
from app.modules.auth.service import RegistrationService
from app.modules.events.exceptions import EventCodeAlreadyExists
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreateRequest
from app.modules.events.service import EventService

pytestmark = pytest.mark.unit


class DatabaseConstraintError(Exception):
    """Expose SQLSTATE and constraint metadata without naming it in the message."""

    sqlstate = "23505"

    def __init__(self, constraint_name: str) -> None:
        self.diag = SimpleNamespace(constraint_name=constraint_name)
        super().__init__("duplicate key")


def test_registration_uses_postgres_constraint_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = MagicMock(spec=Session)
    monkeypatch.setattr(UserRepository, "get_by_email", lambda self, email: None)
    session.commit.side_effect = IntegrityError(
        "INSERT", {}, DatabaseConstraintError("uq_users_email")
    )

    with pytest.raises(EmailAlreadyExists):
        RegistrationService(session).register(
            name="Amit", email="user@example.com", password="correct horse battery staple"
        )
    session.rollback.assert_called_once()


def test_event_creation_uses_postgres_constraint_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = MagicMock(spec=Session)
    monkeypatch.setattr(EventRepository, "get_by_code", lambda self, code: None)
    session.commit.side_effect = IntegrityError(
        "INSERT", {}, DatabaseConstraintError("uq_events_event_code")
    )
    now = datetime(2026, 12, 11, tzinfo=UTC)
    payload = EventCreateRequest(
        event_code="EVT-001",
        name="Concert",
        venue="Hall",
        category="CONCERT",
        starts_at=now + timedelta(days=1),
        ticket_price=Decimal("1.00"),
        available_seats=10,
    )

    with pytest.raises(EventCodeAlreadyExists):
        EventService(session).create(payload, now=now)
    session.rollback.assert_called_once()
