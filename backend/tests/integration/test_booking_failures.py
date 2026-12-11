from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def book(
    client: TestClient,
    headers: dict[str, str],
    event_id: UUID,
    tickets: int = 2,
) -> Response:
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers,
    )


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


def test_failed_booking_creates_no_record(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=2)

    response = book(auth_client, user_headers, event.id, 3)

    assert response.status_code == 409
    assert booking_count(test_engine) == 0
    assert event_inventory(test_engine, event.id) == (5, 2)


def test_persistence_failure_rolls_back_inventory_changes(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=10, available_seats=10)

    def failing_commit(self: Session) -> None:
        self.flush()
        raise RuntimeError("simulated persistence failure")

    monkeypatch.setattr(Session, "commit", failing_commit)

    with pytest.raises(RuntimeError, match="simulated persistence failure"):
        book(auth_client, user_headers, event.id, 2)

    assert event_inventory(test_engine, event.id) == (10, 10)
    assert booking_count(test_engine) == 0


def test_decimal_arithmetic_preserves_exact_monetary_values(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(
        total_capacity=10,
        available_seats=10,
        ticket_price=Decimal("0.10"),
    )

    response = book(auth_client, user_headers, event.id, 3)

    assert response.status_code == 201
    body = response.json()
    assert body["unit_price"] == "0.10"
    assert body["total_price"] == "0.30"


def test_monetary_overflow_leaves_inventory_unchanged(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(
        total_capacity=10,
        available_seats=10,
        ticket_price=Decimal("9999999999.99"),
    )

    response = book(auth_client, user_headers, event.id, 2)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "BOOKING_VALUE_LIMIT_EXCEEDED"
    assert event_inventory(test_engine, event.id) == (10, 10)
    assert booking_count(test_engine) == 0


def test_archived_event_cannot_accept_new_bookings(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(
        total_capacity=10,
        available_seats=10,
        deleted_at=datetime.now(UTC),
    )

    response = book(auth_client, user_headers, event.id, 1)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
    assert booking_count(test_engine) == 0
