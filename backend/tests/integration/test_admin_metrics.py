from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def test_op01_admin_metrics_match_persisted_aggregates(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    upcoming = create_event_record(
        total_capacity=10,
        available_seats=10,
        ticket_price=Decimal("500.00"),
    )
    create_event_record(total_capacity=4, available_seats=0)
    create_event_record(
        total_capacity=5,
        available_seats=5,
        starts_at=datetime.now(UTC) - timedelta(days=1),
    )
    booked = auth_client.post(
        f"/api/events/{upcoming.id}/book", json={"tickets": 2}, headers=user_headers
    )
    assert booked.status_code == 201
    cancelled = auth_client.post(
        f"/api/events/{upcoming.id}/book", json={"tickets": 1}, headers=user_headers
    )
    assert cancelled.status_code == 201
    assert (
        auth_client.post(
            f"/api/bookings/{cancelled.json()['id']}/cancel", headers=user_headers
        ).status_code
        == 200
    )

    response = auth_client.get("/api/admin/metrics", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    with test_engine.connect() as connection:
        persisted = connection.execute(
            text(
                "SELECT (SELECT count(*) FROM events WHERE deleted_at IS NULL), "
                "(SELECT count(*) FROM bookings WHERE status = 'CONFIRMED'), "
                "(SELECT count(*) FROM bookings WHERE status = 'CANCELLED'), "
                "(SELECT COALESCE(SUM(ticket_count), 0) FROM bookings WHERE status = 'CONFIRMED'), "
                "(SELECT COALESCE(SUM(total_price), 0) FROM bookings WHERE status = 'CONFIRMED')"
            )
        ).one()
    assert body["active_events"] == persisted[0]
    assert body["confirmed_bookings"] == persisted[1]
    assert body["cancelled_bookings"] == persisted[2]
    assert body["confirmed_tickets"] == persisted[3]
    assert Decimal(body["confirmed_booking_value"]) == Decimal(persisted[4])
    assert body["active_events"] == 3
    assert body["upcoming_events"] == 2
    assert body["sold_out_events"] == 1
    assert body["upcoming_available_seats"] == 10 - 2
    assert body["confirmed_booking_value"] == "1000.00"


def test_op02_ordinary_user_cannot_access_admin_metrics(
    auth_client: TestClient, user_headers: dict[str, str]
) -> None:
    response = auth_client.get("/api/admin/metrics", headers=user_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_op02_guest_cannot_access_admin_metrics(auth_client: TestClient) -> None:
    response = auth_client.get("/api/admin/metrics")

    assert response.status_code == 401
