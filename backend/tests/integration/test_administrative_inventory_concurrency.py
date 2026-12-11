import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.bookings.exceptions import InsufficientSeats
from app.modules.bookings.schemas import BookingCreateRequest
from app.modules.bookings.service import BookingService
from app.modules.events.exceptions import (
    CapacityBelowAllocatedSeats,
    EventHasConfirmedBookings,
    EventNotFound,
)
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventUpdateRequest
from app.modules.events.service import EventService

pytestmark = [pytest.mark.integration, pytest.mark.concurrency]


def update_request(event: Event, **overrides: object) -> EventUpdateRequest:
    values: dict[str, object] = {
        "event_code": event.event_code,
        "name": event.name,
        "venue": event.venue,
        "category": event.category,
        "starts_at": event.starts_at,
        "ticket_price": event.ticket_price,
        "total_capacity": event.total_capacity,
    }
    values.update(overrides)
    return EventUpdateRequest.model_validate(values)


def verify_event(engine: Engine, event_id: UUID) -> tuple[int, int, int, object, object]:
    with engine.connect() as connection:
        return tuple(
            connection.execute(
                text(
                    "SELECT e.total_capacity, e.available_seats, "
                    "COALESCE(SUM(b.ticket_count) FILTER (WHERE b.status = 'CONFIRMED'), 0), "
                    "e.starts_at, e.deleted_at "
                    "FROM events e LEFT JOIN bookings b ON b.event_id = e.id "
                    "WHERE e.id = :id GROUP BY e.id"
                ),
                {"id": event_id},
            ).one()
        )


@pytest.mark.parametrize("operation", ["add", "reduce", "archive", "reschedule", "price"])
def test_booking_serializes_with_administrative_mutations(
    test_engine: Engine,
    create_event_record: Callable[..., Event],
    auth_client: TestClient,
    user_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
    operation: str,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=2, available_seats=2)
    start = event.starts_at
    barrier = threading.Barrier(2, timeout=10)
    booking_lock = EventRepository.get_by_id_for_update
    admin_lock = EventRepository.get_active_by_id_for_update

    def locked_booking(self: EventRepository, event_id: UUID) -> Event | None:
        barrier.wait()
        return booking_lock(self, event_id)

    def locked_admin(self: EventRepository, event_id: UUID) -> Event | None:
        barrier.wait()
        return admin_lock(self, event_id)

    monkeypatch.setattr(EventRepository, "get_by_id_for_update", locked_booking)
    monkeypatch.setattr(EventRepository, "get_active_by_id_for_update", locked_admin)

    def book() -> str:
        with Session(test_engine, expire_on_commit=False) as session:
            try:
                booking, _ = BookingService(session).create(
                    event.id, BookingCreateRequest(tickets=2), user_id
                )
                return f"booked:{booking.unit_price}"
            except (EventNotFound, InsufficientSeats):
                return "book-rejected"

    def administer() -> str:
        with Session(test_engine, expire_on_commit=False) as session:
            service = EventService(session)
            try:
                if operation == "add":
                    service.add_seats(event.id, 1)
                elif operation == "reduce":
                    service.update(event.id, update_request(event, total_capacity=1))
                elif operation == "archive":
                    service.archive(event.id)
                elif operation == "reschedule":
                    service.update(
                        event.id,
                        update_request(event, starts_at=start + timedelta(days=1)),
                    )
                else:
                    service.update(event.id, update_request(event, ticket_price=Decimal("799.00")))
                return "admin-success"
            except (CapacityBelowAllocatedSeats, EventHasConfirmedBookings):
                return "admin-rejected"

    with ThreadPoolExecutor(max_workers=2) as executor:
        booked = executor.submit(book)
        administered = executor.submit(administer)
        booking_outcome = booked.result(timeout=20)
        admin_outcome = administered.result(timeout=20)

    total, available, allocated, actual_start, deleted_at = verify_event(test_engine, event.id)
    assert available == total - allocated
    if operation == "add":
        assert booking_outcome == "booked:499.99"
        assert admin_outcome == "admin-success"
        assert (total, available, allocated) == (3, 1, 2)
    elif operation == "reduce":
        assert (booking_outcome, admin_outcome) in (
            ("booked:499.99", "admin-rejected"),
            ("book-rejected", "admin-success"),
        )
        assert (total, available, allocated) in ((2, 0, 2), (1, 1, 0))
    elif operation == "archive":
        assert (booking_outcome, admin_outcome) in (
            ("booked:499.99", "admin-rejected"),
            ("book-rejected", "admin-success"),
        )
        assert (deleted_at is None) == (booking_outcome != "book-rejected")
    elif operation == "reschedule":
        assert booking_outcome == "booked:499.99"
        assert admin_outcome in ("admin-success", "admin-rejected")
        expected_start = start if admin_outcome == "admin-rejected" else start + timedelta(days=1)
        assert actual_start == expected_start
    else:
        assert booking_outcome in ("booked:499.99", "booked:799.00")
        assert admin_outcome == "admin-success"
        with test_engine.connect() as connection:
            price = connection.execute(
                text("SELECT ticket_price FROM events WHERE id = :id"),
                {"id": event.id},
            ).scalar_one()
        assert price == Decimal("799.00")


def test_failed_booking_during_seat_addition_rolls_back_before_competitor_commits(
    test_engine: Engine,
    create_event_record: Callable[..., Event],
    auth_client: TestClient,
    user_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=2, available_seats=2)
    barrier = threading.Barrier(2, timeout=10)
    booking_lock = EventRepository.get_by_id_for_update
    admin_lock = EventRepository.get_active_by_id_for_update

    def synchronized_booking(self: EventRepository, event_id: UUID) -> Event | None:
        barrier.wait()
        return booking_lock(self, event_id)

    def synchronized_admin(self: EventRepository, event_id: UUID) -> Event | None:
        barrier.wait()
        return admin_lock(self, event_id)

    monkeypatch.setattr(EventRepository, "get_by_id_for_update", synchronized_booking)
    monkeypatch.setattr(EventRepository, "get_active_by_id_for_update", synchronized_admin)

    original_commit = Session.commit
    failing_worker = threading.local()

    def fail_selected_commit(self: Session) -> None:
        if getattr(failing_worker, "fail", False):
            self.flush()
            raise RuntimeError("simulated booking persistence failure")
        original_commit(self)

    monkeypatch.setattr(Session, "commit", fail_selected_commit)

    def fail_booking() -> None:
        failing_worker.fail = True
        with (
            Session(test_engine) as session,
            pytest.raises(RuntimeError, match="simulated booking persistence failure"),
        ):
            BookingService(session).create(event.id, BookingCreateRequest(tickets=2), user_id)

    def add_seats() -> None:
        with Session(test_engine) as session:
            EventService(session).add_seats(event.id, 1)

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(fail_booking), executor.submit(add_seats)]
        for future in futures:
            future.result(timeout=20)

    assert verify_event(test_engine, event.id)[:3] == (3, 3, 0)


@pytest.mark.parametrize("operation", ["add", "reduce", "archive"])
def test_administrative_lock_refreshes_event_after_competing_booking(
    test_engine: Engine,
    create_event_record: Callable[..., Event],
    auth_client: TestClient,
    user_headers: dict[str, str],
    operation: str,
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=2, available_seats=2)
    with Session(test_engine, expire_on_commit=False) as admin_session:
        initially_read = admin_session.get(Event, event.id)
        assert initially_read is not None
        assert initially_read.available_seats == 2
        with Session(test_engine) as booking_session:
            BookingService(booking_session).create(
                event.id, BookingCreateRequest(tickets=1), user_id
            )
        service = EventService(admin_session)
        if operation == "add":
            service.add_seats(event.id, 1)
            assert verify_event(test_engine, event.id)[:3] == (3, 2, 1)
        elif operation == "reduce":
            with pytest.raises(CapacityBelowAllocatedSeats):
                service.update(event.id, update_request(event, total_capacity=0))
            admin_session.rollback()
            assert verify_event(test_engine, event.id)[:3] == (2, 1, 1)
        else:
            with pytest.raises(EventHasConfirmedBookings):
                service.archive(event.id)
            admin_session.rollback()
            assert verify_event(test_engine, event.id)[4] is None


def test_archival_rechecks_event_start_after_lock_wait(
    test_engine: Engine,
    create_event_record: Callable[..., Event],
    auth_client: TestClient,
    user_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.modules.events.service as event_service

    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record(total_capacity=2, available_seats=2)
    with Session(test_engine) as session:
        BookingService(session).create(event.id, BookingCreateRequest(tickets=1), user_id)
    starts_at = event.starts_at
    after_start = False
    waiting = threading.Event()
    original_lock = EventRepository.get_active_by_id_for_update

    def signal_lock(self: EventRepository, event_id: UUID) -> Event | None:
        waiting.set()
        return original_lock(self, event_id)

    def current_time() -> datetime:
        return starts_at if after_start else starts_at - timedelta(seconds=1)

    monkeypatch.setattr(EventRepository, "get_active_by_id_for_update", signal_lock)
    monkeypatch.setattr(event_service, "utc_now", current_time)

    def archive() -> None:
        with Session(test_engine) as session:
            EventService(session).archive(event.id)

    with Session(test_engine) as blocker:
        blocker.get(Event, event.id, with_for_update=True)
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(archive)
            assert waiting.wait(timeout=10)
            after_start = True
            blocker.commit()
            future.result(timeout=20)

    assert verify_event(test_engine, event.id)[4] is not None
