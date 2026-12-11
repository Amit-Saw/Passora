from datetime import datetime

from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.modules.events.exceptions import InvalidEventStart
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreateRequest


def normalize_event_code(event_code: str) -> str:
    """Trim an event code and normalize it to uppercase."""
    return event_code.strip().upper()


def validate_event_start(starts_at: datetime, now: datetime) -> None:
    """Require a timezone-aware start strictly later than the current instant."""
    if starts_at.tzinfo is None or starts_at.utcoffset() is None:
        raise InvalidEventStart
    if starts_at <= now:
        raise InvalidEventStart


class EventService:
    """Coordinate event use cases and their transaction boundaries."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)

    def create(self, payload: EventCreateRequest, *, now: datetime | None = None) -> Event:
        validate_event_start(payload.starts_at, now or utc_now())
        event = Event(
            event_code=normalize_event_code(payload.event_code),
            name=payload.name,
            venue=payload.venue,
            category=payload.category.value,
            starts_at=payload.starts_at,
            ticket_price=payload.ticket_price,
            total_capacity=payload.available_seats,
            available_seats=payload.available_seats,
        )
        self._events.add(event)
        self._session.commit()
        return event
