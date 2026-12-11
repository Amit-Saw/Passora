from sqlalchemy.orm import Session

from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreateRequest


def normalize_event_code(event_code: str) -> str:
    """Trim an event code and normalize it to uppercase."""
    return event_code.strip().upper()


class EventService:
    """Coordinate event use cases and their transaction boundaries."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)

    def create(self, payload: EventCreateRequest) -> Event:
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
