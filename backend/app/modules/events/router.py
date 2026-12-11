from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.modules.auth.dependencies import (
    Principal,
    get_current_principal,
    require_admin,
)
from app.modules.events.models import Event
from app.modules.events.schemas import EventCreateRequest, EventResponse
from app.modules.events.service import EventService

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventResponse])
def list_upcoming_events(
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> list[Event]:
    return EventService(session).list_upcoming()


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> Event:
    return EventService(session).create(payload)
