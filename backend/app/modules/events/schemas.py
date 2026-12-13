from datetime import datetime
from decimal import Decimal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from app.core.pagination import MAX_PAGE_SIZE
from app.modules.events.models import EventCategory

MAX_TICKET_PRICE = Decimal("9999999999.99")
MAX_EVENT_CAPACITY = 1_000_000
MONEY_QUANTUM = Decimal("0.01")


class EventMetadataRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=200)
    category: EventCategory
    starts_at: AwareDatetime
    ticket_price: Decimal
    description: str | None = Field(default=None, max_length=5000)
    image_url: str | None = Field(default=None, max_length=500)
    banner_url: str | None = Field(default=None, max_length=500)
    image_alt: str | None = Field(default=None, max_length=300)
    image_source: str | None = Field(default=None, max_length=100)
    image_source_url: str | None = Field(default=None, max_length=500)
    image_credit: str | None = Field(default=None, max_length=200)
    is_demo: bool = Field(default=False, strict=True)

    @field_validator("image_url", "banner_url", "image_source_url")
    @classmethod
    def require_trusted_image_host(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value is None:
            return None
        expected_host = (
            "www.pexels.com" if info.field_name == "image_source_url" else "images.pexels.com"
        )
        parsed = urlsplit(value)
        if (
            parsed.scheme != "https"
            or parsed.hostname != expected_host
            or parsed.port is not None
            or parsed.username is not None
            or parsed.password is not None
            or not parsed.path.startswith(
                "/photo/" if info.field_name == "image_source_url" else "/photos/"
            )
        ):
            raise ValueError("Only approved Pexels HTTPS image links are supported.")
        return value

    @field_validator("event_code", mode="before")
    @classmethod
    def trim_event_code_before_length(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("event_code", "name", "venue")
    @classmethod
    def require_non_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be blank.")
        return value

    @field_validator("ticket_price")
    @classmethod
    def require_supported_price(cls, value: Decimal) -> Decimal:
        if not value.is_finite():
            raise ValueError("Ticket price must be finite.")
        if value < 0:
            raise ValueError("Ticket price must not be negative.")
        if value > MAX_TICKET_PRICE:
            raise ValueError("Ticket price exceeds the maximum supported value.")
        if value != value.quantize(MONEY_QUANTUM):
            raise ValueError("Ticket price supports at most two decimal places.")
        return value


class EventCreateRequest(EventMetadataRequest):
    available_seats: int = Field(strict=True, ge=0, le=MAX_EVENT_CAPACITY)


class EventUpdateRequest(EventMetadataRequest):
    total_capacity: int | None = Field(default=None, strict=True, ge=0, le=MAX_EVENT_CAPACITY)


class AddSeatsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seats: int = Field(strict=True, gt=0, le=MAX_EVENT_CAPACITY)


class EventSearchParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, max_length=150)
    venue: str | None = Field(default=None, max_length=200)
    category: EventCategory | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    page: int | None = Field(default=None, ge=1)
    page_size: int | None = Field(default=None, ge=1, le=MAX_PAGE_SIZE)

    @field_validator("name", "venue")
    @classmethod
    def treat_blank_text_as_absent(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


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
    description: str | None = None
    image_url: str | None = None
    has_uploaded_image: bool = False
    banner_url: str | None = None
    image_alt: str | None = None
    image_source: str | None = None
    image_source_url: str | None = None
    image_credit: str | None = None
    is_demo: bool = False
    created_at: datetime


class AdminMetrics(BaseModel):
    """Database-backed administrative summary; no customer identities."""

    active_events: int
    upcoming_events: int
    sold_out_events: int
    confirmed_bookings: int
    cancelled_bookings: int
    confirmed_tickets: int
    upcoming_available_seats: int
    confirmed_booking_value: Decimal
