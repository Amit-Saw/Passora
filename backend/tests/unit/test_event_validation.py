from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.modules.events.exceptions import (
    InvalidDateRange,
    InvalidEventStart,
    InvalidPriceRange,
)
from app.modules.events.schemas import EventCreateRequest, EventSearchParams
from app.modules.events.service import (
    normalize_event_code,
    validate_event_start,
    validate_search_ranges,
)

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def test_normalize_event_code_trims_and_uppercases() -> None:
    assert normalize_event_code("  music-001  ") == "MUSIC-001"


def test_validate_event_start_accepts_future_time() -> None:
    validate_event_start(NOW + timedelta(seconds=1), NOW)


@pytest.mark.parametrize("starts_at", [NOW, NOW - timedelta(seconds=1), NOW - timedelta(days=30)])
def test_validate_event_start_rejects_past_or_current_time(starts_at: datetime) -> None:
    with pytest.raises(InvalidEventStart):
        validate_event_start(starts_at, NOW)


def test_validate_event_start_requires_timezone_aware_value() -> None:
    with pytest.raises(InvalidEventStart):
        validate_event_start(datetime(2026, 12, 11, 13, 0), NOW)


def test_validate_search_ranges_accepts_equal_and_ordered_bounds() -> None:
    validate_search_ranges(
        EventSearchParams(
            date_from=NOW,
            date_to=NOW,
            min_price=Decimal("10.00"),
            max_price=Decimal("10.00"),
        )
    )


def test_validate_search_ranges_rejects_inverted_date_range() -> None:
    with pytest.raises(InvalidDateRange):
        validate_search_ranges(
            EventSearchParams(date_from=NOW, date_to=NOW - timedelta(seconds=1))
        )


def test_validate_search_ranges_rejects_inverted_price_range() -> None:
    with pytest.raises(InvalidPriceRange):
        validate_search_ranges(
            EventSearchParams(min_price=Decimal("2.00"), max_price=Decimal("1.99"))
        )


def test_event_create_request_accepts_free_event_and_zero_capacity() -> None:
    request = EventCreateRequest(
        event_code="FREE-001",
        name="Free Meetup",
        venue="Community Hall",
        category="CONFERENCE",
        starts_at=NOW + timedelta(days=1),
        ticket_price=Decimal("0"),
        available_seats=0,
    )

    assert request.ticket_price == Decimal("0")
    assert request.available_seats == 0
