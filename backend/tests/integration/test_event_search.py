from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def search(
    client: TestClient, headers: dict[str, str], **params: object
) -> Response:
    return client.get("/api/events/search", params=params, headers=headers)


def returned_ids(response: Response) -> list[str]:
    return [event["id"] for event in response.json()]


def test_case_insensitive_partial_name_matching(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(name="Winter Music Festival")
    create_event_record(name="Summer Conference")

    response = search(auth_client, admin_headers, name="music FEST")

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_case_insensitive_partial_venue_matching(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(venue="City Convention Centre")
    create_event_record(venue="Grand Theatre")

    response = search(auth_client, admin_headers, venue="CONVENTION")

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_category_filtering(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(category="CONCERT")
    create_event_record(category="SPORTS")

    response = search(auth_client, admin_headers, category="CONCERT")

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_search_without_filters_matches_discovery(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record()
    create_event_record(starts_at=datetime.now(UTC) - timedelta(hours=1))
    create_event_record(deleted_at=datetime.now(UTC))

    discovery = auth_client.get("/api/events", headers=admin_headers)
    response = search(auth_client, admin_headers)

    assert response.status_code == 200
    assert returned_ids(response) == returned_ids(discovery)


def test_no_matching_events_returns_empty_array(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(name="Winter Music Festival")

    response = search(auth_client, admin_headers, name="nothing matches")

    assert response.status_code == 200
    assert response.json() == []
