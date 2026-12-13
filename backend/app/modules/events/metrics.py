"""Database-backed administrative summary metrics."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.modules.bookings.models import BookingStatus
from app.modules.bookings.repository import BookingRepository
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import AdminMetrics


class AdminMetricsService:
    """Compute persisted aggregates without deriving totals from page slices."""

    def __init__(self, session: Session) -> None:
        self._events = EventRepository(session)
        self._bookings = BookingRepository(session)

    def compute(self, *, now: datetime | None = None) -> AdminMetrics:
        current = now or utc_now()
        confirmed = BookingStatus.CONFIRMED.value
        cancelled = BookingStatus.CANCELLED.value
        return AdminMetrics(
            active_events=self._events.count_all_active(),
            upcoming_events=self._events.count_upcoming(current),
            sold_out_events=self._events.count_sold_out_upcoming(current),
            confirmed_bookings=self._bookings.count_by_status(confirmed),
            cancelled_bookings=self._bookings.count_by_status(cancelled),
            confirmed_tickets=self._bookings.sum_tickets_by_status(confirmed),
            upcoming_available_seats=self._events.sum_upcoming_available_seats(current),
            confirmed_booking_value=self._bookings.sum_total_by_status(confirmed),
        )
