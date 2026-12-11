from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.modules.auth.dependencies import Principal, get_current_principal
from app.modules.bookings.models import BookingStatus
from app.modules.bookings.schemas import (
    BookingCreateRequest,
    BookingEventSummary,
    BookingResponse,
)
from app.modules.bookings.service import BookingService

router = APIRouter(prefix="/events", tags=["bookings"])


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_booking(
    event_id: UUID,
    payload: BookingCreateRequest,
    session: Annotated[Session, Depends(get_db_session)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> BookingResponse:
    booking, event = BookingService(session).create(event_id, payload, principal.id)
    return BookingResponse(
        id=booking.id,
        user_id=booking.user_id,
        event_id=booking.event_id,
        ticket_count=booking.ticket_count,
        unit_price=booking.unit_price,
        total_price=booking.total_price,
        status=BookingStatus(booking.status),
        booked_at=booking.booked_at,
        cancelled_at=booking.cancelled_at,
        event=BookingEventSummary.model_validate(event),
    )
