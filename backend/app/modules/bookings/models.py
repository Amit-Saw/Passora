from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    desc,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class BookingStatus(StrEnum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Booking(Base):
    """Persisted reservation of event seats for one user."""

    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("ticket_count > 0", name="ck_bookings_ticket_count_positive"),
        CheckConstraint(
            "unit_price >= 0 AND unit_price <= 9999999999.99",
            name="ck_bookings_unit_price_range",
        ),
        CheckConstraint(
            "total_price >= 0 AND total_price <= 9999999999.99",
            name="ck_bookings_total_price_range",
        ),
        CheckConstraint(
            "total_price = unit_price * ticket_count",
            name="ck_bookings_total_price_consistent",
        ),
        CheckConstraint("status IN ('CONFIRMED', 'CANCELLED')", name="ck_bookings_status"),
        CheckConstraint(
            "(status = 'CONFIRMED' AND cancelled_at IS NULL) OR "
            "(status = 'CANCELLED' AND cancelled_at IS NOT NULL)",
            name="ck_bookings_status_cancelled_at",
        ),
        CheckConstraint(
            "cancelled_at IS NULL OR cancelled_at >= booked_at",
            name="ck_bookings_cancelled_after_booked",
        ),
        Index("ix_bookings_user_id_booked_at_id", "user_id", desc("booked_at"), desc("id")),
        Index("ix_bookings_event_id", "event_id"),
        UniqueConstraint("user_id", "idempotency_key", name="uq_bookings_user_id_idempotency_key"),
        Index(
            "ix_bookings_event_id_confirmed",
            "event_id",
            postgresql_where=text("status = 'CONFIRMED'"),
        ),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    event_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("events.id", ondelete="RESTRICT"),
        nullable=False,
    )
    ticket_count: Mapped[int] = mapped_column(Integer, nullable=False)
    idempotency_key: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default=BookingStatus.CONFIRMED.value,
        server_default=BookingStatus.CONFIRMED.value,
    )
    booked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
