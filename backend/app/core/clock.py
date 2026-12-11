from datetime import UTC, datetime


def utc_now() -> datetime:
    """Return the current timezone-aware UTC time from the system clock."""
    return datetime.now(UTC)
