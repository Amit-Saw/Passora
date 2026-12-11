from datetime import UTC, datetime, timedelta

import pytest

from app.modules.events.exceptions import InvalidEventStart
from app.modules.events.service import normalize_event_code, validate_event_start

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def test_normalize_event_code_trims_and_uppercases() -> None:
    assert normalize_event_code("  music-001  ") == "MUSIC-001"


def test_validate_event_start_accepts_future_time() -> None:
    validate_event_start(NOW + timedelta(seconds=1), NOW)


@pytest.mark.parametrize(
    "starts_at", [NOW, NOW - timedelta(seconds=1), NOW - timedelta(days=30)]
)
def test_validate_event_start_rejects_past_or_current_time(starts_at: datetime) -> None:
    with pytest.raises(InvalidEventStart):
        validate_event_start(starts_at, NOW)


def test_validate_event_start_requires_timezone_aware_value() -> None:
    with pytest.raises(InvalidEventStart):
        validate_event_start(datetime(2026, 12, 11, 13, 0), NOW)
