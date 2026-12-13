import json
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.modules.events.demo_seed import DemoCatalogue, seed_demo_events, validate_seed_environment
from app.modules.events.models import Event
from app.modules.events.schemas import EventCreateRequest

pytestmark = pytest.mark.integration
CATALOGUE = Path(__file__).resolve().parents[2] / "seed" / "demo-events.json"


@pytest.fixture
def development_seed_settings(integration_settings: Settings) -> Settings:
    """Exercise the dev guard while writes use only the injected disposable test session."""
    return integration_settings.model_copy(
        update={
            "app_env": "development",
            "database_url": "postgresql+psycopg://passora_dev:unused@localhost:5432/passora",
        }
    )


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


def test_corrected_demo_images_match_their_events_without_branded_football() -> None:
    catalogue = DemoCatalogue.model_validate(json.loads(CATALOGUE.read_text(encoding="utf-8")))
    by_code = {event.event_code: event for event in catalogue.events}
    replacements = {
        "DEMO-MUS-008": ("38097863", "DJ mixer"),
        "DEMO-SPT-003": ("12896161", "basketball court"),
        "DEMO-SPT-008": ("12896161", "basketball court"),
        "DEMO-THR-001": ("39027935", "theatre stage"),
    }
    for code, (photo_id, subject) in replacements.items():
        event = by_code[code]
        assert event.image_url is not None and f"/photos/{photo_id}/" in event.image_url
        assert event.banner_url is not None and f"/photos/{photo_id}/" in event.banner_url
        assert event.image_source_url == f"https://www.pexels.com/photo/{photo_id}/"
        assert event.image_alt is not None and subject.lower() in event.image_alt.lower()
        assert event.is_demo is True
    assert all("32190736" not in (event.image_url or "") for event in catalogue.events)


def test_seed_is_opt_in_idempotent_and_never_modifies_existing_events(
    test_engine: Engine, clean_events: None, development_seed_settings: Settings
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
        assert seed_demo_events(session, development_seed_settings, CATALOGUE) == 59
        assert seed_demo_events(session, development_seed_settings, CATALOGUE) == 0
    with test_engine.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM events")) == 60
        assert connection.execute(
            text(
                "SELECT name, total_capacity, available_seats FROM events "
                "WHERE event_code = 'DEMO-MUS-001'"
            )
        ).one() == ("Existing", 5, 3)
        seeded = connection.execute(
            text(
                "SELECT starts_at, ticket_price, is_demo FROM events "
                "WHERE event_code = 'DEMO-MUS-002'"
            )
        ).one()
    source = next(
        item
        for item in json.loads(CATALOGUE.read_text(encoding="utf-8"))["events"]
        if item["event_code"] == "DEMO-MUS-002"
    )
    assert seeded[0] == datetime.fromisoformat(source["starts_at"]).astimezone(UTC)
    assert str(seeded[1]) == source["ticket_price"]
    assert seeded[2] is True


def test_seed_rejects_test_and_production_settings(
    test_engine: Engine,
    clean_events: None,
    integration_settings: Settings,
    development_seed_settings: Settings,
) -> None:
    assert development_seed_settings.test_database_url == integration_settings.test_database_url
    with Session(test_engine) as session:
        for app_env in ("test", "production"):
            with pytest.raises(ValueError, match="development"):
                seed_demo_events(
                    session,
                    development_seed_settings.model_copy(update={"app_env": app_env}),
                    CATALOGUE,
                )
        with pytest.raises(ValueError, match="test database"):
            seed_demo_events(
                session,
                development_seed_settings.model_copy(
                    update={"database_url": development_seed_settings.test_database_url}
                ),
                CATALOGUE,
            )
        with pytest.raises(ValueError, match="local development"):
            seed_demo_events(
                session,
                development_seed_settings.model_copy(
                    update={
                        "database_url": ("postgresql+psycopg://production@remote.example/passora")
                    }
                ),
                CATALOGUE,
                )


def test_explicit_demo_deployment_seed_only_accepts_isolated_neon_target(
    development_seed_settings: Settings,
) -> None:
    demo = development_seed_settings.model_copy(
        update={
            "app_env": "production",
            "database_url": (
                "postgresql+psycopg://passora_demo_owner:unused@"
                "ep-round-field-beye8pkh.c-9.us-east-2.aws.neon.tech:5432/"
                "passora_demo?sslmode=require&channel_binding=require"
            ),
        }
    )
    with pytest.raises(ValueError):
        validate_seed_environment(demo)
    validate_seed_environment(demo, allow_demo_deployment=True)
    for target in (
        demo.database_url.replace("passora_demo_owner", "postgres"),
        demo.database_url.replace("/passora_demo?", "/production?"),
        demo.database_url.replace("ep-round-field-beye8pkh", "ep-other"),
        demo.database_url.replace("sslmode=require", "sslmode=disable"),
        demo.database_url.replace("channel_binding=require", "channel_binding=disable"),
        demo.database_url + "&hostaddr=127.0.0.1",
    ):
        with pytest.raises(ValueError):
            validate_seed_environment(
                demo.model_copy(update={"database_url": target}),
                allow_demo_deployment=True,
            )
    with pytest.raises(ValueError):
        validate_seed_environment(
            demo.model_copy(update={"app_env": "development"}), allow_demo_deployment=True
        )


def test_seed_does_not_change_confirmed_bookings_or_allocated_seats(
    auth_client: TestClient,
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    test_engine: Engine,
    development_seed_settings: Settings,
) -> None:
    event: Event = create_event_record(event_code="DEMO-MUS-001")
    booking = auth_client.post(
        f"/api/events/{event.id}/book", headers=user_headers, json={"tickets": 2}
    )
    assert booking.status_code == 201
    with Session(test_engine) as session:
        assert seed_demo_events(session, development_seed_settings, CATALOGUE) == 59
    with test_engine.connect() as connection:
        assert connection.execute(
            text("SELECT total_capacity, available_seats FROM events WHERE id = :id"),
            {"id": event.id},
        ).one() == (100, 98)
        assert connection.execute(
            text(
                "SELECT ticket_count, status, unit_price, total_price FROM bookings WHERE id = :id"
            ),
            {"id": booking.json()["id"]},
        ).one() == (2, "CONFIRMED", event.ticket_price, event.ticket_price * 2)


def test_invalid_or_expired_catalogue_is_rejected_before_writes(
    test_engine: Engine, clean_events: None, development_seed_settings: Settings, tmp_path: Path
) -> None:
    data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    data["events"][0]["starts_at"] = "2020-01-01T00:00:00+05:30"
    expired = tmp_path / "expired.json"
    expired.write_text(json.dumps(data), encoding="utf-8")
    with Session(test_engine) as session, pytest.raises(ValueError, match="past"):
        seed_demo_events(session, development_seed_settings, expired)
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
