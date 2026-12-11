import threading
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.events.exceptions import EventCodeAlreadyExists
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.schemas import EventCreateRequest
from app.modules.events.service import EventService

pytestmark = [pytest.mark.integration, pytest.mark.concurrency]


def event_request(event_code: str = "MUSIC-001") -> EventCreateRequest:
    return EventCreateRequest(
        event_code=event_code,
        name="Winter Music Festival",
        venue="City Convention Centre",
        category="CONCERT",
        starts_at=datetime.now(UTC) + timedelta(days=30),
        ticket_price=Decimal("499.99"),
        available_seats=100,
    )


def test_concurrent_duplicate_event_creation_persists_at_most_one(
    test_engine: Engine,
    clean_events: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    barrier = threading.Barrier(2, timeout=10)
    original_get_by_code = EventRepository.get_by_code

    def synchronized_get_by_code(
        self: EventRepository, event_code: str
    ) -> Event | None:
        result = original_get_by_code(self, event_code)
        barrier.wait()
        return result

    monkeypatch.setattr(EventRepository, "get_by_code", synchronized_get_by_code)

    outcomes: list[str] = []
    outcomes_lock = threading.Lock()

    def attempt() -> None:
        with Session(test_engine, autoflush=False, expire_on_commit=False) as session:
            try:
                EventService(session).create(event_request())
                outcome = "created"
            except EventCodeAlreadyExists:
                outcome = "conflict"
            with outcomes_lock:
                outcomes.append(outcome)

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=20)

    assert not any(thread.is_alive() for thread in threads)
    assert sorted(outcomes) == ["conflict", "created"]
    with test_engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM events")).scalar_one() == 1
