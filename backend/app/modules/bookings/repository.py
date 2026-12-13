from uuid import UUID

from decimal import Decimal

from sqlalchemy import func, select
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

    def get_by_id(self, booking_id: UUID) -> Booking | None:
        return self._session.get(Booking, booking_id)

    def get_by_idempotency_key(self, user_id: UUID, key: UUID) -> Booking | None:
        return self._session.scalar(
            select(Booking).where(Booking.user_id == user_id, Booking.idempotency_key == key)
        )

    def get_by_id_for_update(self, booking_id: UUID) -> Booking | None:
        return self._session.scalar(
            select(Booking)
            .where(Booking.id == booking_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    def count_by_status(self, status: str) -> int:
        return int(
            self._session.scalar(
                select(func.count()).select_from(Booking).where(Booking.status == status)
            )
            or 0
        )

    def sum_tickets_by_status(self, status: str) -> int:
        return int(
            self._session.scalar(
                select(func.coalesce(func.sum(Booking.ticket_count), 0)).where(
                    Booking.status == status
                )
            )
            or 0
        )

    def sum_total_by_status(self, status: str) -> Decimal:
        value = self._session.scalar(
            select(func.coalesce(func.sum(Booking.total_price), 0)).where(
                Booking.status == status
            )
        )
        return Decimal(value or 0)

    def list_for_user(self, user_id: UUID) -> list[tuple[Booking, Event]]:
        rows = self._session.execute(
            select(Booking, Event)
            .join(Event, Booking.event_id == Event.id)
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        ).all()
        return [(booking, event) for booking, event in rows]
