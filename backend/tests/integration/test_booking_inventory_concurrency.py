import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.bookings.exceptions import (
    BookingAlreadyCancelled,
    EventAlreadyStarted,
    InsufficientSeats,
)
from app.modules.bookings.schemas import BookingCreateRequest
from app.modules.bookings.service import BookingService
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository

pytestmark = [pytest.mark.integration, pytest.mark.concurrency]


def inventory(engine: Engine, event_id: UUID) -> tuple[int, int, int]:
    with engine.connect() as connection:
        return tuple(
            connection.execute(
                text(
                    "SELECT e.total_capacity, e.available_seats, "
                    "COALESCE(SUM(b.ticket_count) FILTER (WHERE b.status = 'CONFIRMED'), 0) "
                    "FROM events e LEFT JOIN bookings b ON b.event_id = e.id "
                    "WHERE e.id = :id GROUP BY e.id"
                ),
                {"id": event_id},
            ).one()
        )


def run_competitors(
    engine: Engine,
    operations: list[Callable[[BookingService], object]],
    monkeypatch: pytest.MonkeyPatch,
) -> list[str]:
    barrier = threading.Barrier(len(operations), timeout=10)
    lock_barrier = threading.Barrier(len(operations), timeout=10)
    original = EventRepository.get_by_id_for_update

    def synchronized_lock(self: EventRepository, event_id: UUID) -> Event | None:
        lock_barrier.wait()
        return original(self, event_id)

    monkeypatch.setattr(EventRepository, "get_by_id_for_update", synchronized_lock)

    def invoke(operation: Callable[[BookingService], object]) -> str:
        with Session(engine, expire_on_commit=False) as session:
            barrier.wait()
            try:
                operation(BookingService(session))
                return "success"
            except (InsufficientSeats, BookingAlreadyCancelled):
                return "rejected"

    with ThreadPoolExecutor(max_workers=len(operations)) as executor:
        futures = [executor.submit(invoke, operation) for operation in operations]
        return [future.result(timeout=20) for future in futures]


@pytest.mark.parametrize(
    "capacity, requested, expected, expected_allocated",
    [
        (3, [2, 2], ["rejected", "success"], 2),
        (4, [2, 2], ["success", "success"], 4),
        (1, [1, 1, 1], ["rejected", "rejected", "success"], 1),
    ],
)
def test_competing_bookings_do_not_oversell(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    capacity: int,
    requested: list[int],
    expected: list[str],
    expected_allocated: int,
    capacity_user_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=capacity, available_seats=capacity)

    def make_booking_operation(tickets: int) -> Callable[[BookingService], object]:
        def attempt(service: BookingService) -> object:
            return service.create(event.id, BookingCreateRequest(tickets=tickets), capacity_user_id)

        return attempt

    results = run_competitors(
        test_engine,
        [make_booking_operation(tickets) for tickets in requested],
        monkeypatch,
    )
    assert sorted(results) == expected
    total, available, allocated = inventory(test_engine, event.id)
    assert total == capacity
    assert available == capacity - allocated
    assert allocated == expected_allocated


@pytest.fixture
def capacity_user_id(auth_client: TestClient, user_headers: dict[str, str]) -> UUID:
    return UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])


def test_competing_cancellations_restore_only_once(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    capacity_user_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    with Session(test_engine) as session:
        booking, _ = BookingService(session).create(
            event.id, BookingCreateRequest(tickets=2), capacity_user_id
        )
        booking_id = booking.id
    results = run_competitors(
        test_engine,
        [lambda service: service.cancel(booking_id, capacity_user_id) for _ in range(2)],
        monkeypatch,
    )
    assert sorted(results) == ["rejected", "success"]
    assert inventory(test_engine, event.id) == (5, 5, 0)


def test_competing_booking_and_cancellation_preserve_inventory(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    capacity_user_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record(total_capacity=2, available_seats=2)
    with Session(test_engine) as session:
        booking, _ = BookingService(session).create(
            event.id, BookingCreateRequest(tickets=2), capacity_user_id
        )
        booking_id = booking.id
    results = run_competitors(
        test_engine,
        [
            lambda service: service.cancel(booking_id, capacity_user_id),
            lambda service: service.create(
                event.id, BookingCreateRequest(tickets=2), capacity_user_id
            ),
        ],
        monkeypatch,
    )
    assert results in (["success", "success"], ["success", "rejected"])
    total, available, allocated = inventory(test_engine, event.id)
    assert total == 2
    assert available == 2 - allocated


@pytest.mark.parametrize("operation", ["book", "cancel"])
def test_lock_wait_uses_time_after_acquiring_event_lock(
    test_engine: Engine,
    clean_users: None,
    create_event_record: Callable[..., Event],
    capacity_user_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
    operation: str,
) -> None:
    import app.modules.bookings.service as booking_service

    starts_at = datetime.now(UTC) + timedelta(days=1)
    event = create_event_record(starts_at=starts_at, total_capacity=2, available_seats=2)
    booking_id: UUID | None = None
    if operation == "cancel":
        with Session(test_engine) as session:
            booking, _ = BookingService(session).create(
                event.id, BookingCreateRequest(tickets=1), capacity_user_id
            )
            booking_id = booking.id

    at_start = False
    waiting = threading.Event()
    original = EventRepository.get_by_id_for_update

    def signal_before_lock(self: EventRepository, event_id: UUID) -> Event | None:
        waiting.set()
        return original(self, event_id)

    monkeypatch.setattr(EventRepository, "get_by_id_for_update", signal_before_lock)

    def current_time() -> datetime:
        return starts_at if at_start else starts_at - timedelta(seconds=1)

    monkeypatch.setattr(booking_service, "utc_now", current_time)

    def attempt() -> str:
        with Session(test_engine, expire_on_commit=False) as session:
            try:
                if operation == "book":
                    BookingService(session).create(
                        event.id, BookingCreateRequest(tickets=1), capacity_user_id
                    )
                else:
                    assert booking_id is not None
                    BookingService(session).cancel(booking_id, capacity_user_id)
            except EventAlreadyStarted:
                return "rejected"
            return "success"

    with Session(test_engine) as blocker:
        blocker.get(Event, event.id, with_for_update=True)
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(attempt)
            assert waiting.wait(timeout=10)
            at_start = True
            blocker.commit()
            assert future.result(timeout=20) == "rejected"
    total, available, allocated = inventory(test_engine, event.id)
    assert total == 2
    assert available == 2 - allocated
    assert allocated == (1 if operation == "cancel" else 0)
