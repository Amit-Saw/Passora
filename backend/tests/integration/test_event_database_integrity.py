from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DataError, IntegrityError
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


def test_duplicate_event_code_violates_uniqueness(db_session: Session, clean_events: None) -> None:
    insert_event(db_session)

    with pytest.raises(IntegrityError):
        insert_event(db_session, id=uuid4())
    db_session.rollback()


@pytest.mark.parametrize(
    "total_capacity, available_seats",
    [(1_000_001, 1_000_001), (1_000_001, 0)],
)
def test_capacity_above_approved_maximum_violates_constraint(
    db_session: Session,
    clean_events: None,
    total_capacity: int,
    available_seats: int,
) -> None:
    with pytest.raises(IntegrityError):
        insert_event(
            db_session,
            total_capacity=total_capacity,
            available_seats=available_seats,
        )
    db_session.rollback()


@pytest.mark.parametrize("ticket_price", [Decimal("-0.01"), Decimal("NaN"), Decimal("Infinity")])
def test_invalid_monetary_values_are_rejected(
    db_session: Session, clean_events: None, ticket_price: Decimal
) -> None:
    with pytest.raises((IntegrityError, DataError)):
        insert_event(db_session, ticket_price=ticket_price)
    db_session.rollback()


def test_unsupported_category_is_rejected(db_session: Session, clean_events: None) -> None:
    with pytest.raises(IntegrityError):
        insert_event(db_session, category="MOVIE")
    db_session.rollback()
