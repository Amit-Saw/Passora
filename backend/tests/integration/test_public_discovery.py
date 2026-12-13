from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def test_guest_can_access_public_discovery(auth_client: TestClient) -> None:
    response = auth_client.get("/api/public/events")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.parametrize("path", ["/api/events", "/api/events/search"])
def test_protected_discovery_still_requires_authentication(
    auth_client: TestClient, path: str
) -> None:
    response = auth_client.get(path)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"


def test_public_search_follows_normal_visibility_rules(
    auth_client: TestClient, create_event_record: Callable[..., Event]
) -> None:
    now = datetime.now(UTC)
    create_event_record(name="Visible Upcoming", starts_at=now + timedelta(days=10))
    create_event_record(name="Started Event", starts_at=now - timedelta(days=1))
    create_event_record(name="Archived Event", deleted_at=now)

    response = auth_client.get("/api/public/events/search")

    assert response.status_code == 200
    names = {event["name"] for event in response.json()}
    assert "Visible Upcoming" in names
    assert "Started Event" not in names
    assert "Archived Event" not in names


def test_public_details_exclude_unavailable_events(
    auth_client: TestClient, create_event_record: Callable[..., Event]
) -> None:
    now = datetime.now(UTC)
    upcoming = create_event_record(starts_at=now + timedelta(days=10))
    started = create_event_record(starts_at=now - timedelta(days=1))
    archived = create_event_record(deleted_at=now)

    assert auth_client.get(f"/api/public/events/{upcoming.id}").status_code == 200
    for event in (started, archived):
        response = auth_client.get(f"/api/public/events/{event.id}")
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"


def test_public_routes_do_not_permit_mutations(
    auth_client: TestClient, create_event_record: Callable[..., Event]
) -> None:
    event = create_event_record()

    assert auth_client.post("/api/public/events", json={}).status_code == 405
    assert auth_client.post(
        f"/api/public/events/{event.id}/book", json={"tickets": 1}
    ).status_code in {404, 405}
