from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EventCategory(StrEnum):
    CONCERT = "CONCERT"
    CONFERENCE = "CONFERENCE"
    SPORTS = "SPORTS"
    THEATRE = "THEATRE"


class Event(Base):
    """Persisted event with its current inventory."""

    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("length(trim(event_code)) > 0", name="ck_events_event_code_not_blank"),
        CheckConstraint(
            "event_code = upper(trim(event_code))", name="ck_events_event_code_normalized"
        ),
        CheckConstraint("length(trim(name)) > 0", name="ck_events_name_not_blank"),
        CheckConstraint("length(trim(venue)) > 0", name="ck_events_venue_not_blank"),
        CheckConstraint(
            "category IN ('CONCERT', 'CONFERENCE', 'SPORTS', 'THEATRE')",
            name="ck_events_category",
        ),
        CheckConstraint(
            "ticket_price >= 0 AND ticket_price <= 9999999999.99",
            name="ck_events_ticket_price_range",
        ),
        CheckConstraint("total_capacity >= 0", name="ck_events_total_capacity_non_negative"),
        CheckConstraint("total_capacity <= 1000000", name="ck_events_total_capacity_maximum"),
        CheckConstraint("available_seats >= 0", name="ck_events_available_seats_non_negative"),
        CheckConstraint(
            "available_seats <= total_capacity",
            name="ck_events_available_seats_within_capacity",
        ),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    event_code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    venue: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    available_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
