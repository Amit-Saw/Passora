import json
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.modules.events.demo_seed import DemoCatalogue, seed_demo_events
from app.modules.events.schemas import EventCreateRequest

pytestmark = pytest.mark.integration
CATALOGUE = Path(__file__).resolve().parents[2] / "seed" / "demo-events.json"


def test_catalogue_has_exactly_sixty_valid_original_records() -> None:
    catalogue = DemoCatalogue.model_validate(json.loads(CATALOGUE.read_text(encoding="utf-8")))
    assert catalogue.demo_only is True
    assert catalogue.currency == "INR"
    assert len(catalogue.events) == 60
    assert len({event.event_code for event in catalogue.events}) == 60
    assert Counter(event.category.value for event in catalogue.events) == {
        "CONCERT": 15,
        "CONFERENCE": 15,
        "SPORTS": 15,
        "THEATRE": 15,
    }
    assert sum(event.available_seats == 0 for event in catalogue.events) == 4
    assert all(
        event.starts_at.utcoffset() == timedelta(hours=5, minutes=30) for event in catalogue.events
    )


def test_seed_is_opt_in_idempotent_and_never_modifies_existing_events(
    test_engine: Engine, clean_events: None, integration_settings: Settings
) -> None:
    with test_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO events (id, event_code, name, venue, category, starts_at, "
                "ticket_price, total_capacity, available_seats) VALUES "
                "(gen_random_uuid(), 'DEMO-MUS-001', 'Existing', 'Existing venue', "
                "'CONCERT', :starts_at, 10, 5, 3)"
            ),
            {"starts_at": datetime.now(UTC) + timedelta(days=45)},
        )
    with Session(test_engine) as session:
        assert seed_demo_events(session, integration_settings, CATALOGUE) == 59
        assert seed_demo_events(session, integration_settings, CATALOGUE) == 0
    with test_engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM events")) == 60
        assert connection.execute(
            text(
                "SELECT name, total_capacity, available_seats FROM events "
                "WHERE event_code = 'DEMO-MUS-001'"
            )
        ).one() == ("Existing", 5, 3)


def test_seed_rejects_test_and_production_settings(
    test_engine: Engine, clean_events: None, integration_settings: Settings
) -> None:
    with Session(test_engine) as session:
        for app_env in ("test", "production"):
            with pytest.raises(ValueError, match="development"):
                seed_demo_events(
                    session, integration_settings.model_copy(update={"app_env": app_env}), CATALOGUE
                )
        with pytest.raises(ValueError, match="test database"):
            seed_demo_events(
                session,
                integration_settings.model_copy(
                    update={"database_url": integration_settings.test_database_url}
                ),
                CATALOGUE,
            )


def test_invalid_or_expired_catalogue_is_rejected_before_writes(
    test_engine: Engine, clean_events: None, integration_settings: Settings, tmp_path: Path
) -> None:
    data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    data["events"][0]["starts_at"] = "2020-01-01T00:00:00+05:30"
    expired = tmp_path / "expired.json"
    expired.write_text(json.dumps(data), encoding="utf-8")
    with Session(test_engine) as session, pytest.raises(ValueError, match="past"):
        seed_demo_events(session, integration_settings, expired)
    with test_engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM events")) == 0
    data["events"][0]["image_url"] = "https://example.invalid/picture.jpg"
    with pytest.raises(ValidationError):
        DemoCatalogue.model_validate(data)


def test_admin_metadata_round_trip_and_validation(
    auth_client: TestClient, admin_headers: dict[str, str], clean_events: None
) -> None:
    payload = {
        "event_code": "DEMO-ROUNDTRIP",
        "name": "Fictional event",
        "venue": "Fictional venue",
        "category": "CONCERT",
        "starts_at": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": "25.00",
        "available_seats": 0,
        "description": "<script>alert('x')</script>",
        "image_url": "https://images.pexels.com/photos/123/photo.jpeg",
        "image_alt": "Illustrative lights",
        "is_demo": True,
    }
    response = auth_client.post("/api/events", headers=admin_headers, json=payload)
    assert response.status_code == 201
    assert response.json()["description"] == payload["description"]
    assert response.json()["image_url"] == payload["image_url"]
    assert response.json()["is_demo"] is True
    event_id = response.json()["id"]
    assert (
        auth_client.get(f"/api/events/{event_id}", headers=admin_headers).json()["image_alt"]
        == payload["image_alt"]
    )
    update = {key: value for key, value in payload.items() if key != "available_seats"}
    update["total_capacity"] = 0
    update["description"] = "Updated description"
    assert (
        auth_client.put(f"/api/events/{event_id}", headers=admin_headers, json=update).json()[
            "description"
        ]
        == "Updated description"
    )
    legacy_update = {
        key: value
        for key, value in update.items()
        if key not in {"description", "image_url", "image_alt", "is_demo"}
    }
    assert (
        auth_client.put(
            f"/api/events/{event_id}", headers=admin_headers, json=legacy_update
        ).json()["description"]
        == "Updated description"
    )
    assert (
        auth_client.post(
            "/api/events",
            headers=admin_headers,
            json={**payload, "image_url": "javascript:alert(1)"},
        ).status_code
        == 422
    )
    assert EventCreateRequest.model_validate(payload).is_demo is True
