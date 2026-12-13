from typing import Annotated
from uuid import UUID

from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.dependencies import get_db_session
from app.core.pagination import (
    Page,
    page_from_values,
    pagination_params,
    set_pagination_headers,
)
from app.core.schemas import error_responses
from app.modules.auth.dependencies import (
    Principal,
    get_current_principal,
    require_admin,
)
from app.modules.events.image_storage import EventImageStore, NeonEventImageStore
from app.modules.events.metrics import AdminMetricsService
from app.modules.events.models import Event
from app.modules.events.schemas import (
    AddSeatsRequest,
    AdminMetrics,
    EventCreateRequest,
    EventResponse,
    EventSearchParams,
    EventUpdateRequest,
)
from app.modules.events.service import EventService

router = APIRouter(prefix="/events", tags=["events"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])
public_router = APIRouter(prefix="/public", tags=["public"])
MAX_IMAGE_BYTES = 5 * 1024 * 1024


class EventImageUrl(BaseModel):
    url: str


def get_event_image_store(request: Request) -> EventImageStore:
    settings = request.app.state.settings
    if not all(
        (
            settings.aws_access_key_id,
            settings.aws_secret_access_key,
            settings.aws_endpoint_url_s3,
            settings.aws_region,
        )
    ):
        raise HTTPException(status_code=503, detail="Image storage is unavailable.")
    return NeonEventImageStore(settings)


def image_content_type(content: bytes, claimed_type: str | None) -> str:
    signatures = {
        "image/jpeg": content.startswith(b"\xff\xd8\xff"),
        "image/png": content.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": content.startswith(b"RIFF") and content[8:12] == b"WEBP",
    }
    if not content or len(content) > MAX_IMAGE_BYTES or not signatures.get(claimed_type or ""):
        raise HTTPException(status_code=422, detail="Upload a JPEG, PNG or WebP image up to 5 MB.")
    return claimed_type or ""


@router.get("", response_model=list[EventResponse], responses=error_responses(401, 422))
def list_upcoming_events(
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
    page: Annotated[Page | None, Depends(pagination_params)],
) -> list[Event]:
    service = EventService(session)
    if page is None:
        return service.list_upcoming()
    items, total = service.list_upcoming_page(page)
    set_pagination_headers(response, page, total)
    return items


@public_router.get("/events", response_model=list[EventResponse], responses=error_responses(422))
def list_public_events(
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    page: Annotated[Page | None, Depends(pagination_params)],
) -> list[Event]:
    """Anonymous read-only discovery; booking remains authenticated."""
    service = EventService(session)
    if page is None:
        return service.list_upcoming()
    items, total = service.list_upcoming_page(page)
    set_pagination_headers(response, page, total)
    return items


@public_router.get(
    "/events/search", response_model=list[EventResponse], responses=error_responses(422)
)
def search_public_events(
    filters: Annotated[EventSearchParams, Query()],
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
) -> list[Event]:
    service = EventService(session)
    page = page_from_values(filters.page, filters.page_size)
    if page is None:
        return service.search(filters)
    items, total = service.search_page(filters, page)
    set_pagination_headers(response, page, total)
    return items


@public_router.get(
    "/events/{event_id}", response_model=EventResponse, responses=error_responses(404, 422)
)
def get_public_event(
    event_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
) -> Event:
    return EventService(session).get_public_event(event_id)


@admin_router.get(
    "/events",
    response_model=list[EventResponse],
    responses=error_responses(401, 403, 422),
)
def list_events_for_admin(
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
    page: Annotated[Page | None, Depends(pagination_params)],
) -> list[Event]:
    service = EventService(session)
    if page is None:
        return service.list_for_admin()
    items, total = service.list_for_admin_page(page)
    set_pagination_headers(response, page, total)
    return items


@admin_router.get(
    "/metrics", response_model=AdminMetrics, responses=error_responses(401, 403)
)
def get_admin_metrics(
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
) -> AdminMetrics:
    return AdminMetricsService(session).compute()


@router.get("/search", response_model=list[EventResponse], responses=error_responses(401, 422))
def search_events(
    filters: Annotated[EventSearchParams, Query()],
    response: Response,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> list[Event]:
    service = EventService(session)
    page = page_from_values(filters.page, filters.page_size)
    if page is None:
        return service.search(filters)
    items, total = service.search_page(filters, page)
    set_pagination_headers(response, page, total)
    return items


@router.get("/{event_id}", response_model=EventResponse, responses=error_responses(401, 404, 422))
def get_event(
    event_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
) -> Event:
    return EventService(session).get_event(event_id)


@router.put(
    "/{event_id}/image",
    response_model=EventResponse,
    responses=error_responses(401, 403, 404, 422),
)
async def upload_event_image(
    event_id: UUID,
    request: Request,
    alt: Annotated[str, Header(alias="X-Image-Alt", min_length=1, max_length=300)],
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(require_admin)],
    store: Annotated[EventImageStore, Depends(get_event_image_store)],
) -> Event:
    if not alt.strip():
        raise HTTPException(status_code=422, detail="Image alternative text is required.")
    parts: list[bytes] = []
    length = 0
    async for part in request.stream():
        length += len(part)
        if length > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=422, detail="Image must be 5 MB or smaller.")
        parts.append(part)
    content = b"".join(parts)
    content_type = image_content_type(content, request.headers.get("Content-Type"))
    try:
        return await run_in_threadpool(
            EventService(session).upload_image, event_id, content, content_type, alt.strip(), store
        )
    except (BotoCoreError, ClientError) as error:
        raise HTTPException(status_code=503, detail="Image storage is unavailable.") from error


@router.get(
    "/{event_id}/image-url",
    response_model=EventImageUrl,
    responses=error_responses(401, 404),
)
def get_event_image_url(
    event_id: UUID,
    session: Annotated[Session, Depends(get_db_session)],
    _: Annotated[Principal, Depends(get_current_principal)],
    store: Annotated[EventImageStore, Depends(get_event_image_store)],
) -> EventImageUrl:
    try:
        return EventImageUrl(url=EventService(session).get_image_url(event_id, store))
    except (BotoCoreError, ClientError) as error:
        raise HTTPException(status_code=503, detail="Image storage is unavailable.") from error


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
