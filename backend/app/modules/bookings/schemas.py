from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.bookings.models import BookingStatus
from app.modules.events.models import EventCategory


class BookingCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tickets: int = Field(strict=True, ge=1)


class BookingEventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    event_code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime


class BookingResponse(BaseModel):
    id: UUID
    user_id: UUID
    event_id: UUID
    ticket_count: int
    unit_price: Decimal
    total_price: Decimal
    status: BookingStatus
    booked_at: datetime
    cancelled_at: datetime | None
    event: BookingEventSummary
