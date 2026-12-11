from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def delete_event(
    client: TestClient, headers: dict[str, str], event_id: UUID
) -> Response:
    return client.delete(f"/api/events/{event_id}", headers=headers)


def persisted_deleted_at(engine: Engine, event_id: UUID) -> object:
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT deleted_at FROM events WHERE id = :id"), {"id": event_id}
        ).scalar_one()


def test_upcoming_event_without_confirmed_bookings_is_archived(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()

    response = delete_event(auth_client, admin_headers, event.id)

    assert response.status_code == 204
    assert response.content == b""
    assert persisted_deleted_at(test_engine, event.id) is not None
    discovery = auth_client.get("/api/events", headers=admin_headers)
    assert discovery.json() == []


def test_started_event_can_be_archived(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(
        starts_at=datetime.now(UTC) - timedelta(hours=1),
        total_capacity=10,
        available_seats=8,
    )

    response = delete_event(auth_client, admin_headers, event.id)

    assert response.status_code == 204
    assert persisted_deleted_at(test_engine, event.id) is not None


def test_upcoming_event_with_confirmed_bookings_cannot_be_archived(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=8)

    response = delete_event(auth_client, admin_headers, event.id)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_HAS_CONFIRMED_BOOKINGS"
    assert persisted_deleted_at(test_engine, event.id) is None


def test_repeated_archival_causes_no_additional_mutation(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()
    assert delete_event(auth_client, admin_headers, event.id).status_code == 204
    archived_at = persisted_deleted_at(test_engine, event.id)

    response = delete_event(auth_client, admin_headers, event.id)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
    assert persisted_deleted_at(test_engine, event.id) == archived_at


def test_archived_event_is_excluded_from_normal_access(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record()
    assert delete_event(auth_client, admin_headers, event.id).status_code == 204

    discovery = auth_client.get("/api/events", headers=admin_headers)
    detail = auth_client.get(f"/api/events/{event.id}", headers=admin_headers)
    admin_listing = auth_client.get("/api/admin/events", headers=admin_headers)

    assert discovery.json() == []
    assert detail.status_code == 404
    assert detail.json()["error"]["code"] == "EVENT_NOT_FOUND"
    assert admin_listing.json() == []
