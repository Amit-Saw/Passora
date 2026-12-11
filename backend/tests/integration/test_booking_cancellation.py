from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password
from app.modules.bookings.models import Booking
from app.modules.events.models import Event

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def create_user(engine: Engine, email: str, role: str = "USER") -> UUID:
    with Session(engine, expire_on_commit=False) as session:
        user = User(
            name="Amit",
            email=email,
            password_hash=hash_password(PASSWORD),
            role=UserRole(role).value,
        )
        session.add(user)
        session.commit()
        return user.id


def create_booking(
    engine: Engine,
    *,
    user_id: UUID,
    event_id: UUID,
    ticket_count: int = 2,
    status: str = "CONFIRMED",
) -> UUID:
    timestamp = datetime.now(UTC)
    with Session(engine, expire_on_commit=False) as session:
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            ticket_count=ticket_count,
            unit_price=Decimal("100.00"),
            total_price=Decimal("100.00") * ticket_count,
            status=status,
            booked_at=timestamp,
            cancelled_at=timestamp if status == "CANCELLED" else None,
        )
        session.add(booking)
        session.commit()
        return booking.id


def cancel(client: TestClient, headers: dict[str, str], booking_id: UUID) -> Response:
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def event_inventory(engine: Engine, event_id: UUID) -> tuple[int, int]:
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event_id},
        ).one()
    return int(row[0]), int(row[1])


def booking_row(engine: Engine, booking_id: UUID) -> dict[str, object]:
    with engine.connect() as connection:
        row = (
            connection.execute(
                text(
                    "SELECT status, cancelled_at, ticket_count, unit_price, "
                    "total_price, user_id, event_id, booked_at FROM bookings "
                    "WHERE id = :id"
                ),
                {"id": booking_id},
            )
            .mappings()
            .one()
        )
    return dict(row)


def register_and_login(client: TestClient, email: str) -> dict[str, str]:
    client.post(
        "/api/auth/register",
        json={"name": "Other", "email": email, "password": PASSWORD},
    )
    login = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_repeated_cancellation_restores_no_additional_seats(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)
    assert cancel(auth_client, user_headers, booking_id).status_code == 200

    response = cancel(auth_client, user_headers, booking_id)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "BOOKING_ALREADY_CANCELLED"
    assert event_inventory(test_engine, event.id) == (10, 10)


def test_another_user_cannot_cancel_booking(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    other_headers = register_and_login(auth_client, "other@example.com")
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    response = cancel(auth_client, other_headers, booking_id)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BOOKING_OWNERSHIP_REQUIRED"
    assert booking_row(test_engine, booking_id)["status"] == "CONFIRMED"
    assert event_inventory(test_engine, event.id) == (10, 8)


def test_admin_cannot_bypass_ownership(
    auth_client: TestClient,
    user_headers: dict[str, str],
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    response = cancel(auth_client, admin_headers, booking_id)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BOOKING_OWNERSHIP_REQUIRED"


@pytest.mark.parametrize("offset", [timedelta(hours=-1), timedelta(0)])
def test_started_event_booking_cannot_be_cancelled(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    offset: timedelta,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(
        starts_at=datetime.now(UTC) + offset,
        total_capacity=10,
        available_seats=8,
    )
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    response = cancel(auth_client, user_headers, booking_id)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_ALREADY_STARTED"
    assert event_inventory(test_engine, event.id) == (10, 8)


def test_unknown_booking_is_rejected(
    auth_client: TestClient, user_headers: dict[str, str], clean_users: None
) -> None:
    response = cancel(auth_client, user_headers, uuid4())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "BOOKING_NOT_FOUND"


def test_cancelling_one_booking_does_not_modify_another(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=6)
    first = create_booking(test_engine, user_id=user_id, event_id=event.id, ticket_count=2)
    second = create_booking(test_engine, user_id=user_id, event_id=event.id, ticket_count=2)

    assert cancel(auth_client, user_headers, first).status_code == 200

    assert booking_row(test_engine, first)["status"] == "CANCELLED"
    assert booking_row(test_engine, second)["status"] == "CONFIRMED"
    assert event_inventory(test_engine, event.id) == (10, 8)


def test_persistence_failure_rolls_back_cancellation(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    def failing_commit(self: Session) -> None:
        self.flush()
        raise RuntimeError("simulated cancellation failure")

    monkeypatch.setattr(Session, "commit", failing_commit)

    with pytest.raises(RuntimeError, match="simulated cancellation failure"):
        cancel(auth_client, user_headers, booking_id)

    row = booking_row(test_engine, booking_id)
    assert row["status"] == "CONFIRMED"
    assert row["cancelled_at"] is None
    assert event_inventory(test_engine, event.id) == (10, 8)


def test_eligible_cancellation_succeeds(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    response = cancel(auth_client, user_headers, booking_id)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(booking_id)
    assert body["status"] == "CANCELLED"
    assert body["cancelled_at"] is not None
    assert body["event"]["id"] == str(event.id)


def test_cancellation_restores_exact_ticket_quantity(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id, ticket_count=2)

    response = cancel(auth_client, user_headers, booking_id)

    assert response.status_code == 200
    assert event_inventory(test_engine, event.id) == (10, 10)


def test_cancellation_preserves_total_capacity(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)

    response = cancel(auth_client, user_headers, booking_id)

    assert response.status_code == 200
    assert event_inventory(test_engine, event.id)[0] == 10


def test_cancellation_preserves_original_booking_attributes(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=10, available_seats=8)
    booking_id = create_booking(test_engine, user_id=user_id, event_id=event.id)
    original = booking_row(test_engine, booking_id)

    cancel(auth_client, user_headers, booking_id)

    cancelled = booking_row(test_engine, booking_id)
    for field in ("ticket_count", "unit_price", "total_price", "user_id", "event_id", "booked_at"):
        assert cancelled[field] == original[field]
    assert cancelled["status"] == "CANCELLED"
    assert cancelled["cancelled_at"] is not None
