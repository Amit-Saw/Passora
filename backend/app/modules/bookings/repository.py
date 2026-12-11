from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.bookings.models import Booking
from app.modules.events.models import Event


class BookingRepository:
    """Persistence operations for bookings."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, booking: Booking) -> Booking:
        self._session.add(booking)
        return booking

    def list_for_user(self, user_id: UUID) -> list[tuple[Booking, Event]]:
        rows = self._session.execute(
            select(Booking, Event)
            .join(Event, Booking.event_id == Event.id)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        ).all()
        return [(booking, event) for booking, event in rows]
