from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.modules.auth.models import User, UserRole
from app.modules.auth.security import hash_password
from app.modules.bookings.models import Booking
from app.modules.events.models import Event

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def create_user(engine: Engine, email: str) -> UUID:
    with Session(engine, expire_on_commit=False) as session:
        user = User(
            name="Amit",
            email=email,
            password_hash=hash_password(PASSWORD),
            role=UserRole.USER.value,
        )
        session.add(user)
        session.commit()
        return user.id


def create_booking(
    engine: Engine,
    *,
    user_id: UUID,
    event_id: UUID,
    ticket_count: int = 1,
    unit_price: Decimal = Decimal("100.00"),
    status: str = "CONFIRMED",
    booked_at: datetime | None = None,
) -> UUID:
    timestamp = booked_at or datetime.now(UTC)
    with Session(engine, expire_on_commit=False) as session:
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            ticket_count=ticket_count,
            unit_price=unit_price,
            total_price=unit_price * ticket_count,
            status=status,
            booked_at=timestamp,
            cancelled_at=timestamp + timedelta(minutes=5) if status == "CANCELLED" else None,
        )
        session.add(booking)
        session.commit()
        return booking.id


def history(client: TestClient, headers: dict[str, str]) -> list[dict[str, object]]:
    response = client.get("/api/bookings/me", headers=headers)
    assert response.status_code == 200
    return response.json()


def test_history_returns_only_owned_bookings(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    owner_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    other_id = create_user(test_engine, "other@example.com")
    event = create_event_record()
    mine = create_booking(test_engine, user_id=owner_id, event_id=event.id)
    create_booking(test_engine, user_id=other_id, event_id=event.id)

    bookings = history(auth_client, user_headers)

    assert [UUID(str(booking["id"])) for booking in bookings] == [mine]


def test_history_includes_confirmed_and_cancelled_bookings(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record()
    confirmed = create_booking(test_engine, user_id=user_id, event_id=event.id)
    cancelled = create_booking(
        test_engine, user_id=user_id, event_id=event.id, status="CANCELLED"
    )

    bookings = history(auth_client, user_headers)

    statuses = {UUID(str(booking["id"])): booking["status"] for booking in bookings}
    assert statuses == {confirmed: "CONFIRMED", cancelled: "CANCELLED"}


def test_same_user_can_hold_independent_bookings(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record()
    first = create_booking(test_engine, user_id=user_id, event_id=event.id, ticket_count=1)
    second = create_booking(test_engine, user_id=user_id, event_id=event.id, ticket_count=2)

    bookings = history(auth_client, user_headers)

    by_id = {UUID(str(booking["id"])): booking for booking in bookings}
    assert set(by_id) == {first, second}
    assert by_id[first]["ticket_count"] == 1
    assert by_id[second]["ticket_count"] == 2


def test_event_price_update_preserves_historical_booking_prices(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(ticket_price=Decimal("100.00"))
    booking_id = create_booking(
        test_engine,
        user_id=user_id,
        event_id=event.id,
        ticket_count=3,
        unit_price=Decimal("100.00"),
    )

    update = auth_client.put(
        f"/api/events/{event.id}",
        json={
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "starts_at": event.starts_at.isoformat(),
            "ticket_price": "250.00",
        },
        headers=admin_headers,
    )
    assert update.status_code == 200

    bookings = history(auth_client, user_headers)

    stored = next(booking for booking in bookings if UUID(str(booking["id"])) == booking_id)
    assert stored["unit_price"] == "100.00"
    assert stored["total_price"] == "300.00"


def test_archived_event_history_remains_accessible(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    archived = create_event_record(deleted_at=datetime.now(UTC))
    booking_id = create_booking(test_engine, user_id=user_id, event_id=archived.id)

    bookings = history(auth_client, user_headers)

    stored = next(booking for booking in bookings if UUID(str(booking["id"])) == booking_id)
    assert stored["event"]["id"] == str(archived.id)


def test_history_is_ordered_by_most_recent_booking(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record()
    now = datetime.now(UTC)
    older = create_booking(
        test_engine,
        user_id=user_id,
        event_id=event.id,
        booked_at=now - timedelta(hours=1),
    )
    newer = create_booking(test_engine, user_id=user_id, event_id=event.id, booked_at=now)

    bookings = history(auth_client, user_headers)

    assert [UUID(str(booking["id"])) for booking in bookings] == [newer, older]
