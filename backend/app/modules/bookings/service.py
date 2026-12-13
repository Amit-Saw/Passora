from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db_errors import is_unique_constraint
from app.modules.bookings.exceptions import (
    BookingAlreadyCancelled,
    BookingNotFound,
    BookingOwnershipRequired,
    BookingValueLimitExceeded,
    EventAlreadyStarted,
    IdempotencyConflict,
    InsufficientSeats,
)
from app.modules.bookings.models import Booking, BookingStatus
from app.modules.bookings.repository import BookingRepository
from app.modules.bookings.schemas import BookingCreateRequest
from app.modules.events.exceptions import EventNotFound
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository

MAX_BOOKING_VALUE = Decimal("9999999999.99")


def validate_booking_eligibility(event: Event, tickets: int, now: datetime) -> None:
    """Validate a booking request against the current locked event state."""
    if event.deleted_at is not None:
        raise EventNotFound(event.id)
    if event.starts_at <= now:
        raise EventAlreadyStarted(event.id)
    if tickets > event.available_seats:
        raise InsufficientSeats(requested=tickets, available=event.available_seats)


def calculate_booking_total(unit_price: Decimal, tickets: int) -> Decimal:
    """Calculate the exact booking value and enforce the monetary limit."""
    total = unit_price * tickets
    if total > MAX_BOOKING_VALUE:
        raise BookingValueLimitExceeded
    return total


def validate_cancellation(
    booking: Booking, event: Event | None, principal_id: UUID, now: datetime
) -> None:
    """Revalidate ownership, status, and event timing against locked state."""
    if booking.user_id != principal_id:
        raise BookingOwnershipRequired(booking.id)
    if booking.status != BookingStatus.CONFIRMED.value:
        raise BookingAlreadyCancelled(booking.id)
    if event is None or event.starts_at <= now:
        raise EventAlreadyStarted(booking.event_id)


class BookingService:
    """Coordinate booking creation within one service-owned transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)
        self._bookings = BookingRepository(session)

    def list_for_user(self, user_id: UUID) -> list[tuple[Booking, Event]]:
        return self._bookings.list_for_user(user_id)

    def cancel(
        self,
        booking_id: UUID,
        principal_id: UUID,
        *,
        now: datetime | None = None,
    ) -> tuple[Booking, Event]:
        booking = self._bookings.get_by_id(booking_id)
        if booking is None:
            raise BookingNotFound(booking_id)
        if booking.user_id != principal_id:
            raise BookingOwnershipRequired(booking_id)

        event = self._events.get_by_id_for_update(booking.event_id)
        locked_booking = self._bookings.get_by_id_for_update(booking_id)
        if locked_booking is None:
            raise BookingNotFound(booking_id)

        current_time = now or utc_now()
        validate_cancellation(locked_booking, event, principal_id, current_time)

        locked_booking.status = BookingStatus.CANCELLED.value
        locked_booking.cancelled_at = current_time
        assert event is not None
        event.available_seats += locked_booking.ticket_count
        self._session.commit()
        return locked_booking, event

    def create(
        self,
        event_id: UUID,
        payload: BookingCreateRequest,
        principal_id: UUID,
        *,
        now: datetime | None = None,
    ) -> tuple[Booking, Event]:
        booking, event, _ = self.create_idempotent(event_id, payload, principal_id, now=now)
        return booking, event

    def create_idempotent(
        self,
        event_id: UUID,
        payload: BookingCreateRequest,
        principal_id: UUID,
        *,
        idempotency_key: UUID | None = None,
        now: datetime | None = None,
    ) -> tuple[Booking, Event, bool]:
        """Create a booking, replaying a matching idempotent request once.

        The key is persisted on the booking in the same transaction, so a failed
        attempt leaves it available. Concurrent duplicates serialize on the
        event row or the unique key; the loser rolls back its inventory change
        before resolving the winner.
        """
        if idempotency_key is not None:
            existing = self._bookings.get_by_idempotency_key(principal_id, idempotency_key)
            if existing is not None:
                return self._replay(existing, event_id, payload.tickets)

        event = self._events.get_by_id_for_update(event_id)
        if event is None:
            raise EventNotFound(event_id)

        current_time = now or utc_now()
        validate_booking_eligibility(event, payload.tickets, current_time)
        total_price = calculate_booking_total(event.ticket_price, payload.tickets)

        booking = Booking(
            user_id=principal_id,
            event_id=event.id,
            ticket_count=payload.tickets,
            unit_price=event.ticket_price,
            total_price=total_price,
            status=BookingStatus.CONFIRMED.value,
            booked_at=current_time,
            idempotency_key=idempotency_key,
        )
        self._bookings.add(booking)
        event.available_seats -= payload.tickets
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if idempotency_key is not None and is_unique_constraint(
                error, "uq_bookings_user_id_idempotency_key"
            ):
                existing = self._bookings.get_by_idempotency_key(principal_id, idempotency_key)
                if existing is not None:
                    return self._replay(existing, event_id, payload.tickets)
            raise
        return booking, event, False

    def _replay(
        self, existing: Booking, event_id: UUID, tickets: int
    ) -> tuple[Booking, Event, bool]:
        if existing.event_id != event_id or existing.ticket_count != tickets:
            raise IdempotencyConflict(existing.id)
        event = self._events.get_by_id(existing.event_id)
        assert event is not None  # The RESTRICT foreign key keeps the event row.
        return existing, event, True
