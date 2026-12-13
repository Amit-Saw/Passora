from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.modules.events.models import Event

pytestmark = pytest.mark.integration


def seed_events(create: Callable[..., Event], count: int = 5, **overrides: object) -> list[Event]:
    now = datetime.now(UTC)
    return [
        create(
            name=f"Paged Event {index}",
            starts_at=now + timedelta(days=index + 1),
            total_capacity=10,
            available_seats=10,
            **overrides,
        )
        for index in range(count)
    ]


def test_ex05_pagination_returns_correct_page_boundaries(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    seed_events(create_event_record)

    first = auth_client.get("/api/events?page=1&page_size=2", headers=user_headers)
    second = auth_client.get("/api/events?page=2&page_size=2", headers=user_headers)
    last = auth_client.get("/api/events?page=3&page_size=2", headers=user_headers)

    assert first.status_code == second.status_code == last.status_code == 200
    assert [len(first.json()), len(second.json()), len(last.json())] == [2, 2, 1]
    ids = [item["id"] for response in (first, second, last) for item in response.json()]
    assert len(ids) == len(set(ids)) == 5
    assert first.headers["x-page"] == "1"
    assert second.headers["x-page"] == "2"
    assert first.headers["x-page-size"] == "2"
    assert first.headers["x-total-count"] == "5"
    assert first.headers["x-total-pages"] == "3"


def test_ex06_pagination_metadata_matches_filtered_results(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    seed_events(create_event_record, category="SPORTS")
    now = datetime.now(UTC)
    create_event_record(
        name="Paginated Concert",
        category="CONCERT",
        starts_at=now + timedelta(days=9),
    )

    response = auth_client.get(
        "/api/events/search?category=CONCERT&page=1&page_size=1", headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.headers["x-total-count"] == "1"
    assert response.headers["x-total-pages"] == "1"


def test_ex07_collection_response_remains_an_array(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    seed_events(create_event_record, 2)

    plain = auth_client.get("/api/events", headers=user_headers)
    paged = auth_client.get("/api/events?page=1&page_size=20", headers=user_headers)

    assert isinstance(plain.json(), list)
    assert isinstance(paged.json(), list)
    assert "x-total-count" not in plain.headers


@pytest.mark.parametrize(
    "query",
    ["page=0", "page_size=0", "page_size=101", "page=-1", "page=abc"],
)
def test_ex08_invalid_pagination_parameters_are_rejected(
    auth_client: TestClient,
    user_headers: dict[str, str],
    query: str,
) -> None:
    response = auth_client.get(f"/api/events?{query}", headers=user_headers)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_public_discovery_supports_pagination(
    auth_client: TestClient,
    create_event_record: Callable[..., Event],
) -> None:
    seed_events(create_event_record, 3)

    response = auth_client.get("/api/public/events?page=1&page_size=2")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.headers["x-total-count"] == "3"


def test_admin_listing_supports_pagination(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
) -> None:
    seed_events(create_event_record, 3)

    response = auth_client.get("/api/admin/events?page=1&page_size=2", headers=admin_headers)

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.headers["x-total-count"] == "3"
