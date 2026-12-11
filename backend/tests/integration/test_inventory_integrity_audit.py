from collections.abc import Callable
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.main import create_app
from app.modules.events.models import Event

pytestmark = pytest.mark.integration

INCONSISTENT_EVENTS = text(
    """
    SELECT e.id
    FROM events e
    LEFT JOIN bookings b ON b.event_id = e.id
    GROUP BY e.id, e.event_code, e.total_capacity, e.available_seats
    HAVING e.available_seats <> e.total_capacity -
        COALESCE(SUM(b.ticket_count) FILTER (WHERE b.status = 'CONFIRMED'), 0)
    """
)


def test_confirmed_booking_prevents_physical_deletion_of_user_or_event(
    test_engine: Engine,
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    user_id = UUID(auth_client.get("/api/auth/me", headers=user_headers).json()["id"])
    event = create_event_record()
    response = auth_client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1},
        headers=user_headers,
    )
    assert response.status_code == 201
    booking_id = UUID(response.json()["id"])
    for table, identifier in (("users", user_id), ("events", event.id)):
        with Session(test_engine) as session:
            with pytest.raises(IntegrityError):
                session.execute(text(f"DELETE FROM {table} WHERE id = :id"), {"id": identifier})
                session.commit()
            session.rollback()
    with test_engine.connect() as connection:
        assert (
            connection.execute(
                text("SELECT count(*) FROM bookings WHERE id = :id"),
                {"id": booking_id},
            ).scalar_one()
            == 1
        )


def test_inventory_audit_finds_no_inconsistency_after_real_mutations(
    test_engine: Engine,
    auth_client: TestClient,
    user_headers: dict[str, str],
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record(total_capacity=5, available_seats=5)
    booked = auth_client.post(
        f"/api/events/{event.id}/book", json={"tickets": 2}, headers=user_headers
    )
    assert booked.status_code == 201
    added = auth_client.post(
        f"/api/events/{event.id}/add-seats", json={"seats": 3}, headers=admin_headers
    )
    assert added.status_code == 200
    with test_engine.connect() as connection:
        assert connection.execute(INCONSISTENT_EVENTS).all() == []
    assert (
        auth_client.post(
            f"/api/bookings/{booked.json()['id']}/cancel", headers=user_headers
        ).status_code
        == 200
    )
    with test_engine.connect() as connection:
        assert connection.execute(INCONSISTENT_EVENTS).all() == []


def test_booking_persists_across_application_restart(
    test_engine: Engine,
    integration_settings: Settings,
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record()
    booked = auth_client.post(
        f"/api/events/{event.id}/book", json={"tickets": 1}, headers=user_headers
    )
    assert booked.status_code == 201
    settings = integration_settings.model_copy(
        update={"database_url": integration_settings.test_database_url}
    )
    with TestClient(create_app(settings)) as restarted:
        history = restarted.get("/api/bookings/me", headers=user_headers)
    assert history.status_code == 200
    assert [booking["id"] for booking in history.json()] == [booked.json()["id"]]
    with test_engine.connect() as connection:
        assert connection.execute(INCONSISTENT_EVENTS).all() == []
