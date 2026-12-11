from sqlalchemy.orm import Session

from app.modules.events.models import Event


class EventRepository:
    """Persistence operations for events."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        self._session.add(event)
        return event
