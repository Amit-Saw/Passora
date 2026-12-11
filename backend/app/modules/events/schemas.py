from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.modules.events.models import EventCategory


class EventCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=200)
    category: EventCategory
    starts_at: AwareDatetime
    ticket_price: Decimal
    available_seats: int


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    event_code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    ticket_price: Decimal
    total_capacity: int
    available_seats: int
    created_at: datetime
