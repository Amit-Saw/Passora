from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def list_admin_events(client: TestClient, headers: dict[str, str]) -> Response:
    return client.get("/api/admin/events", headers=headers)


def returned_ids(response: Response) -> list[str]:
    return [event["id"] for event in response.json()]


def test_admin_listing_includes_all_non_archived_lifecycle_states(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    upcoming = create_event_record()
    sold_out = create_event_record(total_capacity=10, available_seats=0)
    started = create_event_record(starts_at=datetime.now(UTC) - timedelta(hours=1))
    archived = create_event_record(deleted_at=datetime.now(UTC))

    response = list_admin_events(auth_client, admin_headers)

    assert response.status_code == 200
    ids = returned_ids(response)
    assert set(ids) == {str(upcoming.id), str(sold_out.id), str(started.id)}
    assert str(archived.id) not in ids


def test_archived_events_are_excluded_after_archival(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
) -> None:
    event = create_event_record()
    with test_engine.begin() as connection:
        connection.execute(
            text("UPDATE events SET deleted_at = now() WHERE id = :id"),
            {"id": event.id},
        )

    response = list_admin_events(auth_client, admin_headers)

    assert str(event.id) not in returned_ids(response)


def test_empty_admin_listing_returns_empty_array(
    auth_client: TestClient, admin_headers: dict[str, str], clean_events: None
) -> None:
    response = list_admin_events(auth_client, admin_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_admin_listing_rejects_missing_or_invalid_authentication(
    auth_client: TestClient, clean_events: None
) -> None:
    missing = auth_client.get("/api/admin/events")
    assert missing.status_code == 401
    assert missing.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"

    invalid = auth_client.get(
        "/api/admin/events", headers={"Authorization": "Bearer not-a-token"}
    )
    assert invalid.status_code == 401
    assert invalid.json()["error"]["code"] == "INVALID_TOKEN"


def test_user_cannot_access_admin_listing(
    auth_client: TestClient,
    user_headers: dict[str, str],
    clean_events: None,
) -> None:
    response = list_admin_events(auth_client, user_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_admin_listing_follows_deterministic_ordering(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    now = datetime.now(UTC)
    later = create_event_record(starts_at=now + timedelta(days=10))
    same_time_one = create_event_record(starts_at=now + timedelta(days=5))
    same_time_two = create_event_record(starts_at=now + timedelta(days=5))
    earlier = create_event_record(starts_at=now + timedelta(days=1))

    response = list_admin_events(auth_client, admin_headers)

    tied = sorted([str(same_time_one.id), str(same_time_two.id)])
    assert returned_ids(response) == [str(earlier.id), *tied, str(later.id)]
