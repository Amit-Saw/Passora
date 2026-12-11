from sqlalchemy.orm import Session

from app.modules.bookings.models import Booking


class BookingRepository:
    """Persistence operations for bookings."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, booking: Booking) -> Booking:
        self._session.add(booking)
        return booking
