from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.events.models import Event
from app.modules.events.schemas import EventSearchParams

LIKE_ESCAPE = "\\"


def escape_like(value: str) -> str:
    """Treat user text as a literal substring rather than a SQL LIKE pattern."""
    return (
        value.replace(LIKE_ESCAPE, LIKE_ESCAPE * 2)
        .replace("%", f"{LIKE_ESCAPE}%")
        .replace("_", f"{LIKE_ESCAPE}_")
    )


class EventRepository:
    """Persistence operations for events."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        self._session.add(event)
        return event

    def get_by_code(self, event_code: str) -> Event | None:
        return self._session.scalar(select(Event).where(Event.event_code == event_code))

    def get_by_id(self, event_id: UUID) -> Event | None:
        return self._session.get(Event, event_id)

    def get_active_by_id(self, event_id: UUID) -> Event | None:
        return self._session.scalar(
            select(Event).where(Event.id == event_id, Event.deleted_at.is_(None))
        )

    def get_active_by_id_for_update(self, event_id: UUID) -> Event | None:
        return self._session.scalar(
            select(Event)
            .where(Event.id == event_id, Event.deleted_at.is_(None))
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    def get_by_id_for_update(self, event_id: UUID) -> Event | None:
        return self._session.scalar(
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    def list_upcoming(self, now: datetime) -> list[Event]:
        return list(
            self._session.scalars(
                select(Event)
                .where(Event.deleted_at.is_(None), Event.starts_at > now)
                .order_by(Event.starts_at.asc(), Event.id.asc())
            ).all()
        )

    def search(self, filters: EventSearchParams, now: datetime) -> list[Event]:
        query = select(Event).where(Event.deleted_at.is_(None), Event.starts_at > now)
        if filters.name:
            query = query.where(
                Event.name.ilike(f"%{escape_like(filters.name)}%", escape=LIKE_ESCAPE)
            )
        if filters.venue:
            query = query.where(
                Event.venue.ilike(f"%{escape_like(filters.venue)}%", escape=LIKE_ESCAPE)
            )
        if filters.category is not None:
            query = query.where(Event.category == filters.category.value)
        if filters.date_from is not None:
            query = query.where(Event.starts_at >= filters.date_from)
        if filters.date_to is not None:
            query = query.where(Event.starts_at <= filters.date_to)
        if filters.min_price is not None:
            query = query.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(Event.ticket_price <= filters.max_price)
        return list(
            self._session.scalars(query.order_by(Event.starts_at.asc(), Event.id.asc())).all()
        )

    def list_all_active(self) -> list[Event]:
        return list(
            self._session.scalars(
                select(Event)
                .where(Event.deleted_at.is_(None))
                .order_by(Event.starts_at.asc(), Event.id.asc())
            ).all()
        )
