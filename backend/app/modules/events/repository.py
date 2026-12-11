from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.events.models import Event


class EventRepository:
    """Persistence operations for events."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        self._session.add(event)
        return event

    def get_by_code(self, event_code: str) -> Event | None:
        return self._session.scalar(select(Event).where(Event.event_code == event_code))

    def get_active_by_id(self, event_id: UUID) -> Event | None:
        return self._session.scalar(
            select(Event).where(Event.id == event_id, Event.deleted_at.is_(None))
        )

    def list_upcoming(self, now: datetime) -> list[Event]:
        return list(
            self._session.scalars(
                select(Event)
                .where(Event.deleted_at.is_(None), Event.starts_at > now)
                .order_by(Event.starts_at.asc(), Event.id.asc())
            ).all()
        )

    def list_all_active(self) -> list[Event]:
        return list(
            self._session.scalars(
                select(Event)
                .where(Event.deleted_at.is_(None))
                .order_by(Event.starts_at.asc(), Event.id.asc())
            ).all()
        )
