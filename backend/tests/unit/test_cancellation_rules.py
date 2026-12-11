from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from app.modules.bookings.exceptions import (
    BookingAlreadyCancelled,
    BookingOwnershipRequired,
    EventAlreadyStarted,
)
from app.modules.bookings.models import Booking
from app.modules.bookings.service import validate_cancellation
from app.modules.events.models import Event

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
OWNER = uuid4()
OTHER_USER = uuid4()


def make_event(**overrides: object) -> Event:
    values: dict[str, object] = {
        "id": uuid4(),
        "event_code": "CONCERT-001",
        "name": "Winter Music Festival",
        "venue": "City Convention Centre",
        "category": "CONCERT",
        "starts_at": NOW + timedelta(days=1),
        "ticket_price": Decimal("499.99"),
        "total_capacity": 10,
        "available_seats": 8,
        "created_at": NOW,
        "deleted_at": None,
    }
    values.update(overrides)
    return Event(**values)


def make_booking(**overrides: object) -> Booking:
    values: dict[str, object] = {
        "id": uuid4(),
        "user_id": OWNER,
        "event_id": uuid4(),
        "ticket_count": 2,
        "unit_price": Decimal("499.99"),
        "total_price": Decimal("999.98"),
        "status": "CONFIRMED",
        "booked_at": NOW - timedelta(hours=1),
        "cancelled_at": None,
    }
    values.update(overrides)
    return Booking(**values)


def test_reject_cancellation_by_non_owner() -> None:
    with pytest.raises(BookingOwnershipRequired):
        validate_cancellation(make_booking(), make_event(), OTHER_USER, NOW)


@pytest.mark.parametrize("starts_at", [NOW, NOW - timedelta(seconds=1)])
def test_reject_cancellation_at_or_after_event_start(starts_at: datetime) -> None:
    with pytest.raises(EventAlreadyStarted):
        validate_cancellation(make_booking(), make_event(starts_at=starts_at), OWNER, NOW)


def test_reject_repeated_cancellation() -> None:
    booking = make_booking(status="CANCELLED", cancelled_at=NOW)

    with pytest.raises(BookingAlreadyCancelled):
        validate_cancellation(booking, make_event(), OWNER, NOW)


def test_accept_cancellation_one_microsecond_before_start() -> None:
    validate_cancellation(
        make_booking(), make_event(starts_at=NOW + timedelta(microseconds=1)), OWNER, NOW
    )
