import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.bookings.exceptions import IdempotencyConflict, InsufficientSeats
from app.modules.bookings.schemas import BookingCreateRequest
from app.modules.bookings.service import BookingService
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository

pytestmark = pytest.mark.integration


def book(
    client: TestClient,
    headers: dict[str, str],
    event_id: UUID,
    tickets: int = 1,
    key: UUID | None = None,
) -> Response:
    request_headers = dict(headers)
    if key is not None:
        request_headers["Idempotency-Key"] = str(key)
    return client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=request_headers,
    )


def inventory(engine: Engine, event_id: UUID) -> tuple[int, int]:
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event_id},
        ).one()
    return int(row[0]), int(row[1])


def booking_count(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM bookings")).scalar_one())


@pytest.fixture
def customer_id(auth_client: TestClient, user_headers: dict[str, str]) -> UUID:
    return UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])


def second_user_headers(client: TestClient) -> dict[str, str]:
    registration = client.post(
        "/api/auth/register",
        json={
            "name": "Second User",
            "email": "second@example.com",
            "password": "valid-password-15",
        },
    )
    assert registration.status_code == 201
    response = client.post(
        "/api/auth/login",
        json={"email": "second@example.com", "password": "valid-password-15"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_id01_new_key_creates_one_booking(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)

    response = book(auth_client, user_headers, event.id, 1, uuid4())

    assert response.status_code == 201
    assert booking_count(test_engine) == 1
    assert inventory(test_engine, event.id) == (5, 4)


def test_id02_matching_replay_returns_existing_booking(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    first = book(auth_client, user_headers, event.id, 2, key)
    second = book(auth_client, user_headers, event.id, 2, key)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]
    assert booking_count(test_engine) == 1
    assert inventory(test_engine, event.id) == (5, 3)


def test_id03_same_key_different_quantity_conflicts(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    assert book(auth_client, user_headers, event.id, 1, key).status_code == 201

    response = book(auth_client, user_headers, event.id, 2, key)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "IDEMPOTENCY_CONFLICT"
    assert inventory(test_engine, event.id) == (5, 4)
    assert booking_count(test_engine) == 1


def test_id04_same_key_different_event_conflicts(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    first_event = create_event_record(total_capacity=5, available_seats=5)
    second_event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    assert book(auth_client, user_headers, first_event.id, 1, key).status_code == 201

    response = book(auth_client, user_headers, second_event.id, 1, key)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "IDEMPOTENCY_CONFLICT"
    assert inventory(test_engine, second_event.id) == (5, 5)
    assert booking_count(test_engine) == 1


def test_id05_different_users_may_reuse_the_same_key(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    other_headers = second_user_headers(auth_client)

    assert book(auth_client, user_headers, event.id, 1, key).status_code == 201
    assert book(auth_client, other_headers, event.id, 1, key).status_code == 201
    assert booking_count(test_engine) == 2
    assert inventory(test_engine, event.id) == (5, 3)


def test_id06_requests_without_keys_remain_independent(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)

    assert book(auth_client, user_headers, event.id, 1).status_code == 201
    assert book(auth_client, user_headers, event.id, 1).status_code == 201
    assert booking_count(test_engine) == 2
    assert inventory(test_engine, event.id) == (5, 3)


def test_id07_failed_request_does_not_consume_the_key(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=2, available_seats=1)
    key = uuid4()

    failed = book(auth_client, user_headers, event.id, 2, key)
    assert failed.status_code == 409
    assert failed.json()["error"]["code"] == "INSUFFICIENT_SEATS"

    retried = book(auth_client, user_headers, event.id, 1, key)
    assert retried.status_code == 201
    assert booking_count(test_engine) == 1
    assert inventory(test_engine, event.id) == (2, 0)


def run_concurrent(
    engine: Engine,
    operations: list[Callable[[BookingService], str]],
    monkeypatch: pytest.MonkeyPatch,
) -> list[str]:
    start = threading.Barrier(len(operations), timeout=10)
    lock_barrier = threading.Barrier(len(operations), timeout=10)
    original = EventRepository.get_by_id_for_update

    def synchronized_lock(self: EventRepository, event_id: UUID) -> Event | None:
        lock_barrier.wait()
        return original(self, event_id)

    monkeypatch.setattr(EventRepository, "get_by_id_for_update", synchronized_lock)

    def invoke(operation: Callable[[BookingService], str]) -> str:
        with Session(engine, expire_on_commit=False) as session:
            start.wait()
            try:
                return operation(BookingService(session))
            except IdempotencyConflict:
                return "conflict"
            except InsufficientSeats:
                return "rejected"

    with ThreadPoolExecutor(max_workers=len(operations)) as executor:
        futures = [executor.submit(invoke, operation) for operation in operations]
        return [future.result(timeout=30) for future in futures]


def test_id08_concurrent_identical_requests_deduct_inventory_once(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    customer_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()

    def attempt(service: BookingService) -> str:
        _, _, replayed = service.create_idempotent(
            event.id, BookingCreateRequest(tickets=1), customer_id, idempotency_key=key
        )
        return "replayed" if replayed else "created"

    results = run_concurrent(test_engine, [attempt, attempt], monkeypatch)

    assert sorted(results) == ["created", "replayed"]
    assert booking_count(test_engine) == 1
    assert inventory(test_engine, event.id) == (5, 4)


def test_id09_concurrent_cross_event_conflict_rolls_back_loser(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    customer_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first = create_event_record(total_capacity=5, available_seats=5)
    second = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()

    def attempt(event_id: UUID) -> Callable[[BookingService], str]:
        def operation(service: BookingService) -> str:
            _, _, replayed = service.create_idempotent(
                event_id, BookingCreateRequest(tickets=1), customer_id, idempotency_key=key
            )
            return "replayed" if replayed else "created"

        return operation

    results = run_concurrent(test_engine, [attempt(first.id), attempt(second.id)], monkeypatch)

    assert sorted(results) == ["conflict", "created"]
    assert booking_count(test_engine) == 1
    inventories = sorted([inventory(test_engine, first.id), inventory(test_engine, second.id)])
    assert inventories == [(5, 4), (5, 5)]


def test_id10_successful_replay_works_after_event_is_sold_out_or_started(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    first = book(auth_client, user_headers, event.id, 1, key)
    assert first.status_code == 201
    with test_engine.begin() as connection:
        connection.execute(
            text("UPDATE events SET available_seats = 0, starts_at = :past WHERE id = :id"),
            {"past": datetime.now(UTC) - timedelta(days=1), "id": event.id},
        )

    replay = book(auth_client, user_headers, event.id, 1, key)

    assert replay.status_code == 200
    assert replay.json()["id"] == first.json()["id"]


def test_id11_replay_does_not_reactivate_cancelled_booking(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    key = uuid4()
    first = book(auth_client, user_headers, event.id, 1, key)
    booking_id = first.json()["id"]
    cancelled = auth_client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    assert cancelled.status_code == 200
    assert inventory(test_engine, event.id) == (5, 5)

    replay = book(auth_client, user_headers, event.id, 1, key)

    assert replay.status_code == 200
    assert replay.json()["id"] == booking_id
    assert replay.json()["status"] == "CANCELLED"
    assert booking_count(test_engine) == 1
    assert inventory(test_engine, event.id) == (5, 5)
