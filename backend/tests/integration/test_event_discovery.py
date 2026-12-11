from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def list_events(client: TestClient, headers: dict[str, str]) -> Response:
    return client.get("/api/events", headers=headers)


def returned_ids(response: Response) -> list[str]:
    return [event["id"] for event in response.json()]


def test_upcoming_events_are_returned(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    event = create_event_record()

    response = list_events(auth_client, admin_headers)

    assert response.status_code == 200
    assert returned_ids(response) == [str(event.id)]


def test_started_events_are_excluded(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(starts_at=datetime.now(UTC) - timedelta(hours=1))
    upcoming = create_event_record()

    response = list_events(auth_client, admin_headers)

    assert returned_ids(response) == [str(upcoming.id)]


def test_archived_events_are_excluded(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(deleted_at=datetime.now(UTC))
    upcoming = create_event_record()

    response = list_events(auth_client, admin_headers)

    assert returned_ids(response) == [str(upcoming.id)]


def test_sold_out_upcoming_events_remain_visible(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    sold_out = create_event_record(total_capacity=10, available_seats=0)

    response = list_events(auth_client, admin_headers)

    assert returned_ids(response) == [str(sold_out.id)]


def test_empty_discovery_returns_empty_array(
    auth_client: TestClient, admin_headers: dict[str, str], clean_events: None
) -> None:
    response = list_events(auth_client, admin_headers)

    assert response.status_code == 200
    assert response.json() == []
