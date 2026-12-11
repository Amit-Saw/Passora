from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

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


def inventory(engine: Engine, event_id: UUID) -> tuple[int, int]:
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event_id},
        ).one()
    return row[0], row[1]


def add_seats(
    client: TestClient, event_id: UUID, headers: dict[str, str], seats: object
) -> Response:
    return client.post(f"/api/events/{event_id}/add-seats", json={"seats": seats}, headers=headers)


def test_add_seats_preserves_allocations(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=7)
    response = add_seats(auth_client, event.id, admin_headers, 5)
    assert response.status_code == 200
    assert response.json()["total_capacity"] == 15
    assert response.json()["available_seats"] == 12
    assert inventory(test_engine, event.id) == (15, 12)


@pytest.mark.parametrize("seats", [0, -1, True, 1.0, "2"])
def test_invalid_addition_leaves_inventory_unchanged(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    seats: object,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=7)
    response = add_seats(auth_client, event.id, admin_headers, seats)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert inventory(test_engine, event.id) == (10, 7)


def test_addition_above_approved_capacity_leaves_inventory_unchanged(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=999_999, available_seats=999_999)
    response = add_seats(auth_client, event.id, admin_headers, 2)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "CAPACITY_LIMIT_EXCEEDED"
    assert inventory(test_engine, event.id) == (999_999, 999_999)


def test_approved_maximum_capacity_is_allowed(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=999_999, available_seats=999_999)
    response = add_seats(auth_client, event.id, admin_headers, 1)
    assert response.status_code == 200
    assert inventory(test_engine, event.id) == (1_000_000, 1_000_000)


def test_archived_event_cannot_receive_seats(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()
    assert auth_client.delete(f"/api/events/{event.id}", headers=admin_headers).status_code == 204
    response = add_seats(auth_client, event.id, admin_headers, 1)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
    assert inventory(test_engine, event.id) == (100, 100)


def test_add_seats_requires_admin(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()
    response = add_seats(auth_client, event.id, user_headers, 1)
    assert response.status_code == 403
    assert inventory(test_engine, event.id) == (100, 100)


def test_add_seats_unknown_event(auth_client: TestClient, admin_headers: dict[str, str]) -> None:
    response = add_seats(auth_client, uuid4(), admin_headers, 1)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_add_seats_commit_failure_rolls_back_both_inventory_columns(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=7)

    def fail_after_flush(self: Session) -> None:
        self.flush()
        raise RuntimeError("simulated persistence failure")

    monkeypatch.setattr(Session, "commit", fail_after_flush)
    with pytest.raises(RuntimeError, match="simulated persistence failure"):
        add_seats(auth_client, event.id, admin_headers, 5)
    assert inventory(test_engine, event.id) == (10, 7)


def test_capacity_equal_to_allocations_leaves_no_availability(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=7)
    response = auth_client.put(
        f"/api/events/{event.id}",
        json=update_payload(event, total_capacity=3),
        headers=admin_headers,
    )
    assert response.status_code == 200
    assert inventory(test_engine, event.id) == (3, 0)


def test_capacity_reduction_cannot_invalidate_confirmed_booking(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)
    booked = auth_client.post(
        f"/api/events/{event.id}/book", json={"tickets": 3}, headers=user_headers
    )
    assert booked.status_code == 201
    response = auth_client.put(
        f"/api/events/{event.id}",
        json=update_payload(event, total_capacity=2, name="Should Not Change"),
        headers=admin_headers,
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CAPACITY_BELOW_ALLOCATED_SEATS"
    assert inventory(test_engine, event.id) == (10, 7)
    with test_engine.connect() as connection:
        status = connection.execute(
            text("SELECT status FROM bookings WHERE id = :id"),
            {"id": UUID(booked.json()["id"])},
        ).scalar_one()
        name = connection.execute(
            text("SELECT name FROM events WHERE id = :id"),
            {"id": event.id},
        ).scalar_one()
    assert status == "CONFIRMED"
    assert name == event.name


def test_direct_availability_update_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()
    response = auth_client.put(
        f"/api/events/{event.id}",
        json=update_payload(event, available_seats=0),
        headers=admin_headers,
    )
    assert response.status_code == 422
    assert inventory(test_engine, event.id) == (100, 100)


def test_create_rejects_capacity_above_approved_maximum(
    auth_client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    from datetime import UTC, datetime, timedelta

    response = auth_client.post(
        "/api/events",
        json={
            "event_code": "OVER-LIMIT",
            "name": "Over Limit",
            "venue": "Hall",
            "category": "CONCERT",
            "starts_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            "ticket_price": "1.00",
            "available_seats": 1_000_001,
        },
        headers=admin_headers,
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
