from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def update_payload(event: Event, **overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_code": event.event_code,
        "name": event.name,
        "venue": event.venue,
        "category": event.category,
        "starts_at": event.starts_at.isoformat(),
        "ticket_price": str(event.ticket_price),
        "total_capacity": event.total_capacity,
    }
    payload.update(overrides)
    return payload


def put_event(
    client: TestClient,
    headers: dict[str, str],
    event_id: UUID,
    payload: dict[str, object],
) -> Response:
    return client.put(f"/api/events/{event_id}", json=payload, headers=headers)


def persisted_event(engine: Engine, event_id: UUID) -> dict[str, object]:
    with engine.connect() as connection:
        row = (
            connection.execute(
                text(
                    "SELECT event_code, name, venue, category, starts_at, "
                    "ticket_price, total_capacity, available_seats FROM events "
                    "WHERE id = :id"
                ),
                {"id": event_id},
            )
            .mappings()
            .one()
        )
    return dict(row)


def test_admin_updates_editable_metadata(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record()
    new_start = datetime.now(UTC) + timedelta(days=60)

    response = put_event(
        auth_client,
        admin_headers,
        event.id,
        update_payload(
            event,
            event_code="  music-002 ",
            name="Updated Festival",
            venue="Main Convention Centre",
            category="THEATRE",
            starts_at=new_start.isoformat(),
            ticket_price="599.99",
            total_capacity=90,
        ),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event.id)
    assert body["event_code"] == "MUSIC-002"
    assert body["name"] == "Updated Festival"
    assert body["venue"] == "Main Convention Centre"
    assert body["category"] == "THEATRE"
    assert body["ticket_price"] == "599.99"
    assert body["total_capacity"] == 90
    assert body["available_seats"] == 90


def test_updating_to_duplicate_event_code_fails(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(event_code="MUSIC-001")
    event = create_event_record(event_code="MUSIC-002")

    response = put_event(
        auth_client,
        admin_headers,
        event.id,
        update_payload(event, event_code=" music-001 "),
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_CODE_ALREADY_EXISTS"


def test_failed_update_preserves_original_event_data(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(event_code="MUSIC-001")
    original = persisted_event(test_engine, event.id)
    create_event_record(event_code="MUSIC-002")

    response = put_event(
        auth_client,
        admin_headers,
        event.id,
        update_payload(event, event_code="MUSIC-002", name="Changed Name"),
    )

    assert response.status_code == 409
    assert persisted_event(test_engine, event.id) == original
