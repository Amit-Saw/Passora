from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine, text

pytestmark = pytest.mark.integration


def event_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_code": "MUSIC-001",
        "name": "Winter Music Festival",
        "venue": "City Convention Centre",
        "category": "CONCERT",
        "starts_at": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": "499.99",
        "available_seats": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client: TestClient, headers: dict[str, str], **overrides: object) -> Response:
    return client.post("/api/events", json=event_payload(**overrides), headers=headers)


def count_events(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM events")).scalar_one())


def test_past_or_current_start_time_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
) -> None:
    response = create_event(
        auth_client,
        admin_headers,
        starts_at=(datetime.now(UTC) - timedelta(minutes=1)).isoformat(),
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_EVENT_START"
    assert count_events(test_engine) == 0


def test_duplicate_normalized_event_code_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
) -> None:
    first = create_event(auth_client, admin_headers, event_code="music-001")

    assert first.status_code == 201
    assert first.json()["event_code"] == "MUSIC-001"

    duplicate = create_event(auth_client, admin_headers, event_code=" MUSIC-001 ")

    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "EVENT_CODE_ALREADY_EXISTS"
    assert count_events(test_engine) == 1


def test_event_code_length_is_checked_after_trimming(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    clean_events: None,
) -> None:
    code = "X" * 32
    response = create_event(auth_client, admin_headers, event_code=f" {code.lower()} ")

    assert response.status_code == 201
    assert response.json()["event_code"] == code


@pytest.mark.parametrize(
    "ticket_price", ["-0.01", "-100", "499.999", "10000000000.00", "NaN", "Infinity"]
)
def test_invalid_price_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
    ticket_price: str,
) -> None:
    response = create_event(auth_client, admin_headers, ticket_price=ticket_price)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert count_events(test_engine) == 0


@pytest.mark.parametrize("available_seats", [-1, "10", True])
def test_invalid_capacity_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
    available_seats: object,
) -> None:
    response = create_event(auth_client, admin_headers, available_seats=available_seats)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert count_events(test_engine) == 0


def test_unsupported_category_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
) -> None:
    response = create_event(auth_client, admin_headers, category="MOVIE")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert count_events(test_engine) == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"event_code": "   "},
        {"name": "   "},
        {"venue": "   "},
    ],
)
def test_blank_text_fields_are_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
    overrides: dict[str, object],
) -> None:
    response = create_event(auth_client, admin_headers, **overrides)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert count_events(test_engine) == 0


def test_timezone_naive_start_time_is_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
) -> None:
    naive_start = (datetime.now() + timedelta(days=1)).isoformat()

    response = create_event(auth_client, admin_headers, starts_at=naive_start)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert count_events(test_engine) == 0
