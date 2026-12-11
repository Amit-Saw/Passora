from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def get_event(client: TestClient, headers: dict[str, str], event_id: UUID) -> Response:
    return client.get(f"/api/events/{event_id}", headers=headers)


def test_valid_event_detail_is_returned(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record()

    response = get_event(auth_client, admin_headers, event.id)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event.id)
    assert body["event_code"] == event.event_code
    assert body["name"] == event.name
    assert body["venue"] == event.venue
    assert body["category"] == event.category
    assert body["total_capacity"] == event.total_capacity
    assert body["available_seats"] == event.available_seats


def test_unknown_event_is_unavailable(
    auth_client: TestClient, admin_headers: dict[str, str]
) -> None:
    response = get_event(auth_client, admin_headers, uuid4())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_archived_event_is_unavailable(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(deleted_at=datetime.now(UTC))

    response = get_event(auth_client, admin_headers, event.id)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
