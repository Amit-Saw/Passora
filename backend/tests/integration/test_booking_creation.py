from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def book(
    client: TestClient,
    headers: dict[str, str],
    event_id: UUID,
    tickets: object = 2,
) -> Response:
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers,
    )


def current_user_id(client: TestClient, headers: dict[str, str]) -> str:
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    return response.json()["id"]


def event_inventory(engine: Engine, event_id: UUID) -> tuple[int, int]:
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event_id},
        ).one()
    return int(row[0]), int(row[1])


def booking_count(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM bookings")).scalar_one())


def test_sold_out_event_booking_fails(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(total_capacity=2, available_seats=0)

    response = book(auth_client, user_headers, event.id, 1)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "INSUFFICIENT_SEATS"


def test_insufficient_inventory_is_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=2)

    response = book(auth_client, user_headers, event.id, 3)

    assert response.status_code == 409
    error = response.json()["error"]
    assert error["code"] == "INSUFFICIENT_SEATS"
    assert error["details"] == {"requested_tickets": 3, "available_seats": 2}
    assert event_inventory(test_engine, event.id) == (5, 2)
    assert booking_count(test_engine) == 0


@pytest.mark.parametrize("tickets", [0, -1, 1.5, True, "2", None])
def test_invalid_ticket_quantities_are_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    tickets: object,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = book(auth_client, user_headers, event.id, tickets)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert booking_count(test_engine) == 0
    assert event_inventory(test_engine, event.id) == (10, 10)


def test_missing_ticket_quantity_is_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = auth_client.post(f"/api/events/{event.id}/book", json={}, headers=user_headers)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert booking_count(test_engine) == 0


def test_unknown_event_is_rejected(
    auth_client: TestClient, user_headers: dict[str, str], clean_events: None
) -> None:
    response = book(auth_client, user_headers, uuid4(), 1)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_started_event_is_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(
        starts_at=datetime.now(UTC) - timedelta(hours=1),
        total_capacity=10,
        available_seats=10,
    )

    response = book(auth_client, user_headers, event.id, 1)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_ALREADY_STARTED"
    assert event_inventory(test_engine, event.id) == (10, 10)
    assert booking_count(test_engine) == 0


def test_booking_at_exact_event_start_is_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(
        starts_at=datetime.now(UTC),
        total_capacity=10,
        available_seats=10,
    )

    response = book(auth_client, user_headers, event.id, 1)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_ALREADY_STARTED"


def test_valid_booking_creates_confirmed_reservation(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = book(auth_client, user_headers, event.id, 2)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "CONFIRMED"
    assert body["ticket_count"] == 2
    assert body["event_id"] == str(event.id)
    assert body["cancelled_at"] is None
    assert body["booked_at"]
    assert body["event"]["id"] == str(event.id)
    assert body["event"]["event_code"] == event.event_code


def test_successful_booking_deducts_exact_ticket_quantity(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = book(auth_client, user_headers, event.id, 3)

    assert response.status_code == 201
    assert event_inventory(test_engine, event.id) == (10, 7)
    assert booking_count(test_engine) == 1


def test_unit_and_total_price_snapshots_are_correct(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(
        total_capacity=10,
        available_seats=10,
        ticket_price=Decimal("499.99"),
    )

    response = book(auth_client, user_headers, event.id, 2)

    assert response.status_code == 201
    body = response.json()
    assert body["unit_price"] == "499.99"
    assert body["total_price"] == "999.98"


def test_booking_all_remaining_seats_succeeds(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=2, available_seats=2)

    response = book(auth_client, user_headers, event.id, 2)

    assert response.status_code == 201
    assert event_inventory(test_engine, event.id) == (2, 0)


def test_booking_ownership_comes_from_authenticated_identity(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = book(auth_client, user_headers, event.id, 1)

    assert response.status_code == 201
    assert response.json()["user_id"] == current_user_id(auth_client, user_headers)


@pytest.mark.parametrize(
    "extra_fields",
    [
        {"user_id": "550e8400-e29b-41d4-a716-446655440000"},
        {"unit_price": "1.00"},
        {"total_price": "1.00"},
        {"status": "CANCELLED"},
        {"booked_at": "2026-12-11T00:00:00Z"},
    ],
)
def test_client_supplied_price_and_ownership_fields_are_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    extra_fields: dict[str, str],
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    response = auth_client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1, **extra_fields},
        headers=user_headers,
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert booking_count(test_engine) == 0
    assert event_inventory(test_engine, event.id) == (10, 10)
