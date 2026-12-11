from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def event_update(event: Event, **overrides: object) -> dict[str, object]:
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


def book(client: TestClient, event: Event, headers: dict[str, str]) -> str:
    response = client.post(f"/api/events/{event.id}/book", json={"tickets": 2}, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def test_confirmed_booking_rejects_rescheduling_and_archival(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)
    booking_id = book(auth_client, event, user_headers)

    update = auth_client.put(
        f"/api/events/{event.id}",
        json=event_update(event, starts_at=(event.starts_at + timedelta(days=1)).isoformat()),
        headers=admin_headers,
    )
    archive = auth_client.delete(f"/api/events/{event.id}", headers=admin_headers)

    assert update.status_code == 409
    assert update.json()["error"]["code"] == "EVENT_HAS_CONFIRMED_BOOKINGS"
    assert archive.status_code == 409
    assert archive.json()["error"]["code"] == "EVENT_HAS_CONFIRMED_BOOKINGS"
    with test_engine.connect() as connection:
        row = connection.execute(
            text("SELECT starts_at, deleted_at, available_seats FROM events WHERE id = :id"),
            {"id": event.id},
        ).one()
        booking_status = connection.execute(
            text("SELECT status FROM bookings WHERE id = :id"),
            {"id": UUID(booking_id)},
        ).scalar_one()
    assert row[0] == event.starts_at
    assert row[1] is None
    assert row[2] == 8
    assert booking_status == "CONFIRMED"


def test_cancelled_booking_allows_rescheduling_then_archival_without_erasing_history(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)
    booking_id = book(auth_client, event, user_headers)
    cancelled = auth_client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    assert cancelled.status_code == 200

    new_start = datetime.now(UTC) + timedelta(days=90)
    rescheduled = auth_client.put(
        f"/api/events/{event.id}",
        json=event_update(event, starts_at=new_start.isoformat(), ticket_price="899.00"),
        headers=admin_headers,
    )
    assert rescheduled.status_code == 200
    assert auth_client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204

    history = auth_client.get("/api/bookings/me", headers=user_headers)
    assert history.status_code == 200
    assert len(history.json()) == 1
    record = history.json()[0]
    assert record["id"] == booking_id
    assert record["status"] == "CANCELLED"
    assert record["unit_price"] == "499.99"
    assert record["total_price"] == "999.98"
    with test_engine.connect() as connection:
        seats = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event.id},
        ).one()
    assert seats == (10, 10)


def test_same_start_with_confirmed_booking_is_not_rescheduling(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)
    book(auth_client, event, user_headers)
    update = auth_client.put(
        f"/api/events/{event.id}",
        json=event_update(event, name="Renamed", ticket_price="899.00"),
        headers=admin_headers,
    )
    assert update.status_code == 200
    assert update.json()["name"] == "Renamed"
    assert update.json()["available_seats"] == 8
