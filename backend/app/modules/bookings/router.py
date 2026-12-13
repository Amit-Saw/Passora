from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.core.schemas import error_responses
from app.modules.auth.dependencies import Principal, get_current_principal
from app.modules.bookings.models import Booking, BookingStatus
from app.modules.bookings.schemas import (
    BookingCreateRequest,
    BookingEventSummary,
    BookingResponse,
)
from app.modules.bookings.service import BookingService
from app.modules.events.models import Event

router = APIRouter(prefix="/events", tags=["bookings"])
history_router = APIRouter(prefix="/bookings", tags=["bookings"])


def booking_response(booking: Booking, event: Event) -> BookingResponse:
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


@history_router.get("/me", response_model=list[BookingResponse], responses=error_responses(401))
def list_my_bookings(
    session: Annotated[Session, Depends(get_db_session)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> list[BookingResponse]:
    records = BookingService(session).list_for_user(principal.id)
    return [booking_response(booking, event) for booking, event in records]


@history_router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    responses=error_responses(401, 403, 404, 409, 422),
)
def cancel_booking(
    booking_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> BookingResponse:
    booking, event = BookingService(session).cancel(booking_id, principal.id)
    return booking_response(booking, event)


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(401, 404, 409, 422),
)
def create_booking(
    event_id: UUID,
    payload: BookingCreateRequest,
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    principal: Annotated[Principal, Depends(get_current_principal)],
    idempotency_key: Annotated[UUID | None, Header(alias="Idempotency-Key")] = None,
) -> BookingResponse:
    booking, event, replayed = BookingService(session).create_idempotent(
        event_id, payload, principal.id, idempotency_key=idempotency_key
    )
    if replayed:
        response.status_code = status.HTTP_200_OK
    return booking_response(booking, event)
