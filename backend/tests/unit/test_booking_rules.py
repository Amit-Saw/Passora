from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.modules.bookings.exceptions import (
    BookingValueLimitExceeded,
    EventAlreadyStarted,
    InsufficientSeats,
)
from app.modules.bookings.schemas import BookingCreateRequest
from app.modules.bookings.service import (
    calculate_booking_total,
    validate_booking_eligibility,
)
from app.modules.events.exceptions import EventNotFound
from app.modules.events.models import Event

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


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
        "available_seats": 10,
        "created_at": NOW,
        "deleted_at": None,
    }
    values.update(overrides)
    return Event(**values)


@pytest.mark.parametrize("tickets", [0, -1, 1.5, True, "2", None])
def test_booking_request_rejects_invalid_ticket_quantities(tickets: Any) -> None:
    with pytest.raises(ValidationError):
        BookingCreateRequest(tickets=tickets)


def test_validate_eligibility_rejects_insufficient_availability() -> None:
    with pytest.raises(InsufficientSeats) as error:
        validate_booking_eligibility(make_event(available_seats=2), 3, NOW)

    assert error.value.requested == 3
    assert error.value.available == 2


@pytest.mark.parametrize(
    "overrides",
    [
        {"starts_at": NOW},
        {"starts_at": NOW - timedelta(seconds=1)},
        {"deleted_at": NOW},
    ],
)
def test_validate_eligibility_rejects_started_or_archived_events(
    overrides: dict[str, object],
) -> None:
    with pytest.raises((EventAlreadyStarted, EventNotFound)):
        validate_booking_eligibility(make_event(**overrides), 1, NOW)


def test_calculate_booking_total_is_exact() -> None:
    assert calculate_booking_total(Decimal("499.99"), 3) == Decimal("1499.97")


def test_calculate_booking_total_rejects_overflow() -> None:
    with pytest.raises(BookingValueLimitExceeded):
        calculate_booking_total(Decimal("9999999999.99"), 2)
