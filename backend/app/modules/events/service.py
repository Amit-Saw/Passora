from datetime import datetime
from logging import getLogger
from uuid import UUID, uuid4

from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.pagination import Page
from app.core.db_errors import is_unique_constraint
from app.modules.events.exceptions import (
    CapacityBelowAllocatedSeats,
    CapacityIncreaseNotAllowed,
    CapacityLimitExceeded,
    EventCodeAlreadyExists,
    EventHasConfirmedBookings,
    EventNotFound,
    InvalidDateRange,
    InvalidEventStart,
    InvalidPriceRange,
)
from app.modules.events.image_storage import EventImageStore
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import (
    MAX_EVENT_CAPACITY,
    EventCreateRequest,
    EventSearchParams,
    EventUpdateRequest,
)

logger = getLogger(__name__)


def normalize_event_code(event_code: str) -> str:
    """Trim an event code and normalize it to uppercase."""
    return event_code.strip().upper()


def validate_search_ranges(filters: EventSearchParams) -> None:
    """Reject inverted start-time or price ranges."""
    if (
        filters.date_from is not None
        and filters.date_to is not None
        and filters.date_from > filters.date_to
    ):
        raise InvalidDateRange
    if (
        filters.min_price is not None
        and filters.max_price is not None
        and filters.min_price > filters.max_price
    ):
        raise InvalidPriceRange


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

    def list_upcoming(self, *, now: datetime | None = None) -> list[Event]:
        return self._events.list_upcoming(now or utc_now())

    def search(self, filters: EventSearchParams, *, now: datetime | None = None) -> list[Event]:
        validate_search_ranges(filters)
        return self._events.search(filters, now or utc_now())

    def list_for_admin(self) -> list[Event]:
        return self._events.list_all_active()

    def list_upcoming_page(self, page: Page, *, now: datetime | None = None) -> tuple[list[Event], int]:
        current = now or utc_now()
        return (
            self._events.list_upcoming(current, offset=page.offset, limit=page.size),
            self._events.count_upcoming(current),
        )

    def search_page(
        self, filters: EventSearchParams, page: Page, *, now: datetime | None = None
    ) -> tuple[list[Event], int]:
        validate_search_ranges(filters)
        current = now or utc_now()
        return (
            self._events.search(
                filters, current, offset=page.offset, limit=page.size
            ),
            self._events.count_search(filters, current),
        )

    def list_for_admin_page(self, page: Page) -> tuple[list[Event], int]:
        return (
            self._events.list_all_active(offset=page.offset, limit=page.size),
            self._events.count_all_active(),
        )

    def add_seats(self, event_id: UUID, seats: int) -> Event:
        event = self._events.get_active_by_id_for_update(event_id)
        if event is None:
            raise EventNotFound(event_id)
        if event.total_capacity + seats > MAX_EVENT_CAPACITY:
            raise CapacityLimitExceeded
        event.total_capacity += seats
        event.available_seats += seats
        self._session.commit()
        return event

    def update(
        self, event_id: UUID, payload: EventUpdateRequest, *, now: datetime | None = None
    ) -> Event:
        event = self._events.get_active_by_id_for_update(event_id)
        if event is None:
            raise EventNotFound(event_id)

        event_code = normalize_event_code(payload.event_code)
        existing = self._events.get_by_code(event_code)
        if existing is not None and existing.id != event.id:
            raise EventCodeAlreadyExists(event_code)

        allocated_seats = event.total_capacity - event.available_seats
        if payload.starts_at != event.starts_at:
            if allocated_seats > 0:
                raise EventHasConfirmedBookings(event_id)
            validate_event_start(payload.starts_at, now or utc_now())

        total_capacity = (
            event.total_capacity if payload.total_capacity is None else payload.total_capacity
        )
        if total_capacity > event.total_capacity:
            raise CapacityIncreaseNotAllowed(event_id)
        if total_capacity < allocated_seats:
            raise CapacityBelowAllocatedSeats(event_id)

        event.event_code = event_code
        event.name = payload.name
        event.venue = payload.venue
        event.category = payload.category.value
        event.starts_at = payload.starts_at
        event.ticket_price = payload.ticket_price
        event.total_capacity = total_capacity
        event.available_seats = total_capacity - allocated_seats
        for field in (
            "description",
            "image_url",
            "banner_url",
            "image_alt",
            "image_source",
            "image_source_url",
            "image_credit",
            "is_demo",
        ):
            if field in payload.model_fields_set:
                setattr(event, field, getattr(payload, field))
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if is_unique_constraint(error, "uq_events_event_code"):
                raise EventCodeAlreadyExists(event_code) from error
            raise
        return event

    def archive(self, event_id: UUID, *, now: datetime | None = None) -> None:
        event = self._events.get_active_by_id_for_update(event_id)
        if event is None:
            raise EventNotFound(event_id)
        current_time = now or utc_now()
        allocated_seats = event.total_capacity - event.available_seats
        if event.starts_at > current_time and allocated_seats > 0:
            raise EventHasConfirmedBookings(event_id)
        event.deleted_at = current_time
        self._session.commit()

    def get_event(self, event_id: UUID) -> Event:
        event = self._events.get_active_by_id(event_id)
        if event is None:
            raise EventNotFound(event_id)
        return event

    def get_public_event(self, event_id: UUID, *, now: datetime | None = None) -> Event:
        """Return an upcoming, non-archived event for anonymous discovery."""
        event = self._events.get_active_by_id(event_id)
        if event is None or event.starts_at <= (now or utc_now()):
            raise EventNotFound(event_id)
        return event

    def upload_image(
        self,
        event_id: UUID,
        content: bytes,
        content_type: str,
        alt: str,
        store: EventImageStore,
    ) -> Event:
        event = self._events.get_active_by_id_for_update(event_id)
        if event is None:
            raise EventNotFound(event_id)
        key = f"events/{event_id}/{uuid4().hex}"
        previous_key = event.image_object_key
        store.upload(key, content, content_type)
        event.image_object_key = key
        event.image_alt = alt
        event.image_url = None
        event.banner_url = None
        event.image_source = "Admin upload"
        event.image_source_url = None
        event.image_credit = None
        try:
            self._session.commit()
        except Exception:
            self._session.rollback()
            try:
                store.delete(key)
            except (BotoCoreError, ClientError):
                logger.exception("Unable to remove unreferenced event image")
            raise
        if previous_key:
            try:
                store.delete(previous_key)
            except (BotoCoreError, ClientError):
                logger.exception("Unable to remove replaced event image")
        return event

    def get_image_url(self, event_id: UUID, store: EventImageStore) -> str:
        event = self.get_event(event_id)
        if not event.image_object_key:
            raise EventNotFound(event_id)
        return store.signed_url(event.image_object_key)

    def create(self, payload: EventCreateRequest, *, now: datetime | None = None) -> Event:
        validate_event_start(payload.starts_at, now or utc_now())
        event_code = normalize_event_code(payload.event_code)
        if self._events.get_by_code(event_code) is not None:
            raise EventCodeAlreadyExists(event_code)
        event = Event(
            event_code=event_code,
            name=payload.name,
            venue=payload.venue,
            category=payload.category.value,
            starts_at=payload.starts_at,
            ticket_price=payload.ticket_price,
            total_capacity=payload.available_seats,
            available_seats=payload.available_seats,
            **payload.model_dump(
                include={
                    "description",
                    "image_url",
                    "banner_url",
                    "image_alt",
                    "image_source",
                    "image_source_url",
                    "image_credit",
                    "is_demo",
                }
            ),
        )
        self._events.add(event)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if is_unique_constraint(error, "uq_events_event_code"):
                raise EventCodeAlreadyExists(event_code) from error
            raise
        return event
