from collections.abc import Callable
from decimal import Decimal
from uuid import UUID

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
            text(
                "SELECT total_capacity, available_seats FROM events WHERE id = :id"
            ),
            {"id": event_id},
        ).one()
    return int(row[0]), int(row[1])


def booking_count(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM bookings")).scalar_one())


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
