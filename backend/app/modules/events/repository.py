from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, func, select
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

    def list_upcoming(
        self, now: datetime, *, offset: int | None = None, limit: int | None = None
    ) -> list[Event]:
        query = (
            select(Event)
            .where(Event.deleted_at.is_(None), Event.starts_at > now)
            .order_by(Event.starts_at.asc(), Event.id.asc())
        )
        if offset is not None:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)
        return list(self._session.scalars(query).all())

    def count_upcoming(self, now: datetime) -> int:
        return int(
            self._session.scalar(
                select(func.count())
                .select_from(Event)
                .where(Event.deleted_at.is_(None), Event.starts_at > now)
            )
            or 0
        )

    def count_sold_out_upcoming(self, now: datetime) -> int:
        return int(
            self._session.scalar(
                select(func.count())
                .select_from(Event)
                .where(
                    Event.deleted_at.is_(None),
                    Event.starts_at > now,
                    Event.available_seats == 0,
                )
            )
            or 0
        )

    def sum_upcoming_available_seats(self, now: datetime) -> int:
        return int(
            self._session.scalar(
                select(func.coalesce(func.sum(Event.available_seats), 0)).where(
                    Event.deleted_at.is_(None), Event.starts_at > now
                )
            )
            or 0
        )

    def _search_query(self, filters: EventSearchParams, now: datetime) -> Select[Event]:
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
        return query

    def search(
        self,
        filters: EventSearchParams,
        now: datetime,
        *,
        offset: int | None = None,
        limit: int | None = None,
    ) -> list[Event]:
        query = self._search_query(filters, now).order_by(Event.starts_at.asc(), Event.id.asc())
        if offset is not None:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)
        return list(self._session.scalars(query).all())

    def count_search(self, filters: EventSearchParams, now: datetime) -> int:
        query = self._search_query(filters, now).with_only_columns(
            func.count(), maintain_column_froms=True
        )
        return int(self._session.scalar(query) or 0)

    def list_all_active(
        self, *, offset: int | None = None, limit: int | None = None
    ) -> list[Event]:
        query = (
            select(Event)
            .where(Event.deleted_at.is_(None))
            .order_by(Event.starts_at.asc(), Event.id.asc())
        )
        if offset is not None:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)
        return list(self._session.scalars(query).all())

    def count_all_active(self) -> int:
        return int(
            self._session.scalar(
                select(func.count()).select_from(Event).where(Event.deleted_at.is_(None))
            )
            or 0
        )
