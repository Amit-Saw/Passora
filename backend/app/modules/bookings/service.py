from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.modules.bookings.exceptions import (
    BookingValueLimitExceeded,
    EventAlreadyStarted,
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


class BookingService:
    """Coordinate booking creation within one service-owned transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._events = EventRepository(session)
        self._bookings = BookingRepository(session)

    def list_for_user(self, user_id: UUID) -> list[tuple[Booking, Event]]:
        return self._bookings.list_for_user(user_id)

    def create(
        self,
        event_id: UUID,
        payload: BookingCreateRequest,
        principal_id: UUID,
        *,
        now: datetime | None = None,
    ) -> tuple[Booking, Event]:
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
        )
        self._bookings.add(booking)
        event.available_seats -= payload.tickets
        self._session.commit()
        return booking, event
