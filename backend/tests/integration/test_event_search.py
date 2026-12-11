from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def search(client: TestClient, headers: dict[str, str], **params: object) -> Response:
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


def test_inclusive_date_boundaries(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(starts_at=datetime.now(UTC) + timedelta(days=5))
    create_event_record(starts_at=datetime.now(UTC) + timedelta(days=6))
    boundary = matching.starts_at.isoformat()

    response = search(auth_client, admin_headers, date_from=boundary, date_to=boundary)

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_inclusive_price_boundaries(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(ticket_price=Decimal("499.99"))
    create_event_record(ticket_price=Decimal("500.00"))

    response = search(auth_client, admin_headers, min_price="499.99", max_price="499.99")

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_multiple_filters_use_and_semantics(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    matching = create_event_record(name="Winter Music Festival", category="CONCERT")
    create_event_record(name="Winter Music Festival", category="SPORTS")
    create_event_record(name="Summer Festival", category="CONCERT")

    response = search(
        auth_client,
        admin_headers,
        name="Winter",
        category="CONCERT",
        max_price="1000",
    )

    assert response.status_code == 200
    assert returned_ids(response) == [str(matching.id)]


def test_inverted_date_range_is_rejected(
    auth_client: TestClient, admin_headers: dict[str, str], clean_events: None
) -> None:
    response = search(
        auth_client,
        admin_headers,
        date_from="2026-12-12T00:00:00Z",
        date_to="2026-12-11T00:00:00Z",
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_DATE_RANGE"


def test_inverted_price_range_is_rejected(
    auth_client: TestClient, admin_headers: dict[str, str], clean_events: None
) -> None:
    response = search(auth_client, admin_headers, min_price="100", max_price="50")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_PRICE_RANGE"


def test_wildcard_characters_are_treated_literally(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    percent_match = create_event_record(name="100% Music Night")
    create_event_record(name="100X Music Night")
    underscore_match = create_event_record(name="Night_Live")
    create_event_record(name="NightXLive")

    percent_response = search(auth_client, admin_headers, name="100%")
    underscore_response = search(auth_client, admin_headers, name="Night_Live")

    assert returned_ids(percent_response) == [str(percent_match.id)]
    assert returned_ids(underscore_response) == [str(underscore_match.id)]


def test_sql_like_malicious_input_cannot_alter_query_behaviour(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(name="Winter Music Festival")

    response = search(auth_client, admin_headers, name="' OR 1=1 --")

    assert response.status_code == 200
    assert response.json() == []


def test_no_matching_events_returns_empty_array(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    create_event_record(name="Winter Music Festival")

    response = search(auth_client, admin_headers, name="nothing matches")

    assert response.status_code == 200
    assert response.json() == []
