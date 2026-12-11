from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.core.schemas import error_responses
from app.modules.auth.dependencies import (
    Principal,
    get_current_principal,
    require_admin,
)
from app.modules.events.models import Event
from app.modules.events.schemas import (
    AddSeatsRequest,
    EventCreateRequest,
    EventResponse,
    EventSearchParams,
    EventUpdateRequest,
)
from app.modules.events.service import EventService

router = APIRouter(prefix="/events", tags=["events"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("", response_model=list[EventResponse], responses=error_responses(401))
def list_upcoming_events(
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> list[Event]:
    return EventService(session).list_upcoming()


@admin_router.get(
    "/events", response_model=list[EventResponse], responses=error_responses(401, 403)
)
def list_events_for_admin(
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> list[Event]:
    return EventService(session).list_for_admin()


@router.get("/search", response_model=list[EventResponse], responses=error_responses(401, 422))
def search_events(
    filters: Annotated[EventSearchParams, Query()],
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> list[Event]:
    return EventService(session).search(filters)


@router.get("/{event_id}", response_model=EventResponse, responses=error_responses(401, 404, 422))
def get_event(
    event_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> Event:
    return EventService(session).get_event(event_id)


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=error_responses(401, 403, 404, 409, 422),
)
def delete_event(
    event_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> Response:
    EventService(session).archive(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put(
    "/{event_id}",
    response_model=EventResponse,
    responses=error_responses(401, 403, 404, 409, 422),
)
def update_event(
    event_id: UUID,
    payload: EventUpdateRequest,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> Event:
    return EventService(session).update(event_id, payload)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse,
    responses=error_responses(401, 403, 404, 422),
)
def add_seats(
    event_id: UUID,
    payload: AddSeatsRequest,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> Event:
    return EventService(session).add_seats(event_id, payload.seats)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(401, 403, 409, 422),
)
def create_event(
    payload: EventCreateRequest,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> Event:
    return EventService(session).create(payload)
