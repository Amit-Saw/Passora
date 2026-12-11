from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

pytestmark = pytest.mark.integration

INSERT_USER = text(
    """
    INSERT INTO users (id, name, email, password_hash, role, created_at)
    VALUES (:id, 'Amit', :email, 'argon2-hash', 'USER', now())
    """
)

INSERT_EVENT = text(
    """
    INSERT INTO events (
        id, event_code, name, venue, category, starts_at, ticket_price,
        total_capacity, available_seats, created_at
    )
    VALUES (
        :id, :event_code, 'Winter Music Festival', 'City Convention Centre',
        'CONCERT', :starts_at, 499.99, 100, 100, now()
    )
    """
)

INSERT_BOOKING = text(
    """
    INSERT INTO bookings (
        id, user_id, event_id, ticket_count, unit_price, total_price,
        status, booked_at, cancelled_at
    )
    VALUES (
        :id, :user_id, :event_id, :ticket_count, :unit_price, :total_price,
        :status, :booked_at, :cancelled_at
    )
    """
)


@pytest.fixture
def user_and_event(db_session: Session, clean_events: None) -> tuple[UUID, UUID]:
    user_id = uuid4()
    event_id = uuid4()
    db_session.execute(INSERT_USER, {"id": user_id, "email": f"{user_id.hex}@example.com"})
    db_session.execute(
        INSERT_EVENT,
        {
            "id": event_id,
            "event_code": f"EVT-{event_id.hex[:10].upper()}",
            "starts_at": datetime.now(UTC) + timedelta(days=30),
        },
    )
    db_session.commit()
    return user_id, event_id


def booking_values(user_id: UUID, event_id: UUID, **overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "id": uuid4(),
        "user_id": user_id,
        "event_id": event_id,
        "ticket_count": 2,
        "unit_price": Decimal("499.99"),
        "total_price": Decimal("999.98"),
        "status": "CONFIRMED",
        "booked_at": datetime.now(UTC),
        "cancelled_at": None,
    }
    values.update(overrides)
    return values


def test_invalid_foreign_key_is_rejected(
    db_session: Session, user_and_event: tuple[UUID, UUID]
) -> None:
    _, event_id = user_and_event

    with pytest.raises(IntegrityError):
        db_session.execute(INSERT_BOOKING, booking_values(uuid4(), event_id))
        db_session.commit()
    db_session.rollback()


def test_non_positive_booking_quantity_is_rejected(
    db_session: Session, user_and_event: tuple[UUID, UUID]
) -> None:
    user_id, event_id = user_and_event

    with pytest.raises(IntegrityError):
        db_session.execute(
            INSERT_BOOKING,
            booking_values(
                user_id,
                event_id,
                ticket_count=0,
                total_price=Decimal("0.00"),
            ),
        )
        db_session.commit()
    db_session.rollback()


@pytest.mark.parametrize(
    "overrides",
    [
        {"status": "CONFIRMED", "cancelled_at": datetime.now(UTC)},
        {"status": "CANCELLED", "cancelled_at": None},
    ],
)
def test_inconsistent_cancellation_timestamp_is_rejected(
    db_session: Session,
    user_and_event: tuple[UUID, UUID],
    overrides: dict[str, object],
) -> None:
    user_id, event_id = user_and_event

    with pytest.raises(IntegrityError):
        db_session.execute(INSERT_BOOKING, booking_values(user_id, event_id, **overrides))
        db_session.commit()
    db_session.rollback()


def test_incorrect_booking_total_is_rejected(
    db_session: Session, user_and_event: tuple[UUID, UUID]
) -> None:
    user_id, event_id = user_and_event

    with pytest.raises(IntegrityError):
        db_session.execute(
            INSERT_BOOKING,
            booking_values(user_id, event_id, total_price=Decimal("1.00")),
        )
        db_session.commit()
    db_session.rollback()
