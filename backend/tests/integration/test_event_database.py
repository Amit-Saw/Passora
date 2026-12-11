from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

pytestmark = pytest.mark.integration

INSERT_EVENT = text(
    """
    INSERT INTO events (
        id, event_code, name, venue, category, starts_at, ticket_price,
        total_capacity, available_seats, created_at
    )
    VALUES (
        :id, :event_code, :name, :venue, :category, :starts_at, :ticket_price,
        :total_capacity, :available_seats, :created_at
    )
    """
)


def event_values(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "id": uuid4(),
        "event_code": "CONCERT-001",
        "name": "Winter Music Festival",
        "venue": "City Convention Centre",
        "category": "CONCERT",
        "starts_at": datetime.now(UTC) + timedelta(days=30),
        "ticket_price": Decimal("499.99"),
        "total_capacity": 100,
        "available_seats": 100,
        "created_at": datetime.now(UTC),
    }
    values.update(overrides)
    return values


def insert_event(session: Session, **overrides: object) -> None:
    session.execute(INSERT_EVENT, event_values(**overrides))
    session.commit()


def test_negative_capacity_is_rejected(db_session: Session, clean_events: None) -> None:
    with pytest.raises(IntegrityError):
        insert_event(db_session, total_capacity=-1, available_seats=0)
    db_session.rollback()


def test_negative_available_seats_are_rejected(
    db_session: Session, clean_events: None
) -> None:
    with pytest.raises(IntegrityError):
        insert_event(db_session, available_seats=-1)
    db_session.rollback()


def test_availability_above_capacity_is_rejected(
    db_session: Session, clean_events: None
) -> None:
    with pytest.raises(IntegrityError):
        insert_event(db_session, total_capacity=5, available_seats=6)
    db_session.rollback()
