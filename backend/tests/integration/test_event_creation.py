from datetime import UTC, datetime, timedelta
from decimal import Decimal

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


def test_admin_creates_valid_event(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    test_engine: Engine,
    clean_events: None,
) -> None:
    response = create_event(auth_client, admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["event_code"] == "MUSIC-001"
    assert body["name"] == "Winter Music Festival"
    assert body["venue"] == "City Convention Centre"
    assert body["category"] == "CONCERT"
    assert body["ticket_price"] == "499.99"
    assert body["total_capacity"] == 100
    assert body["available_seats"] == 100
    assert set(body) == {
        "id",
        "event_code",
        "name",
        "venue",
        "category",
        "starts_at",
        "ticket_price",
        "total_capacity",
        "available_seats",
        "created_at",
        "description",
        "image_url",
        "has_uploaded_image",
        "banner_url",
        "image_alt",
        "image_source",
        "image_source_url",
        "image_credit",
        "is_demo",
    }
    assert body["description"] is None
    assert body["is_demo"] is False

    with test_engine.connect() as connection:
        row = connection.execute(text("SELECT total_capacity, available_seats FROM events")).one()
    assert row == (100, 100)


def test_free_event_creation_succeeds(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    clean_events: None,
) -> None:
    response = create_event(auth_client, admin_headers, ticket_price="0")

    assert response.status_code == 201
    assert Decimal(response.json()["ticket_price"]) == Decimal("0.00")


def test_zero_capacity_event_creation_succeeds(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    clean_events: None,
) -> None:
    response = create_event(auth_client, admin_headers, available_seats=0)

    assert response.status_code == 201
    body = response.json()
    assert body["total_capacity"] == 0
    assert body["available_seats"] == 0
