"""Explicit, development-only, insert-only demonstration catalogue seeding."""

import json
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.config import Settings
from app.modules.events.models import Event
from app.modules.events.schemas import EventCreateRequest

DEFAULT_CATALOGUE = Path(__file__).resolve().parents[3] / "seed" / "demo-events.json"


class DemoEvent(EventCreateRequest):
    city: str = Field(min_length=1, max_length=200)
    is_demo: Literal[True]


class DemoCatalogue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset: Literal["Passora curated demonstration events"]
    version: Literal[1]
    demo_only: Literal[True]
    currency: Literal["INR"]
    timezone: Literal["Asia/Kolkata"]
    notice: str
    image_license_reference: str
    image_delivery_note: str
    events: list[DemoEvent] = Field(min_length=60, max_length=60)

    @model_validator(mode="after")
    def validate_distribution(self) -> "DemoCatalogue":
        codes = [event.event_code for event in self.events]
        if len(set(codes)) != len(codes):
            raise ValueError("Demo event codes must be unique.")
        if Counter(event.category.value for event in self.events) != {
            "CONCERT": 15,
            "CONFERENCE": 15,
            "SPORTS": 15,
            "THEATRE": 15,
        }:
            raise ValueError("Demo catalogue must contain 15 events per category.")
        if any(
            event.starts_at.utcoffset() != timedelta(hours=5, minutes=30) for event in self.events
        ):
            raise ValueError("Demo event dates must be in Asia/Kolkata (+05:30).")
        return self


def validate_seed_environment(settings: Settings, *, allow_demo_deployment: bool = False) -> None:
    if allow_demo_deployment:
        target = make_url(settings.database_url)
        if (
            settings.app_env != "production"
            or target.drivername != "postgresql+psycopg"
            or target.host != "ep-round-field-beye8pkh.c-9.us-east-2.aws.neon.tech"
            or (target.port or 5432) != 5432
            or target.database != "passora_demo"
            or target.username != "passora_demo_owner"
            or dict(target.query) != {"sslmode": "require", "channel_binding": "require"}
        ):
            raise ValueError("Demo deployment seed requires the isolated Neon demo target.")
        return
    if settings.app_env != "development":
        raise ValueError("Demo events can only be seeded in development.")
    if settings.database_url == settings.test_database_url:
        raise ValueError("Refusing to seed the configured test database.")
    target = make_url(settings.database_url)
    if (
        target.host not in {"localhost", "127.0.0.1"}
        or target.database not in {"passora", "passora_dev", "passora_demo"}
        or target.username != "passora_dev"
    ):
        raise ValueError("Demo seed requires the approved local development database account.")


def seed_demo_events(
    session: Session,
    settings: Settings,
    catalogue_path: Path = DEFAULT_CATALOGUE,
    *,
    now: datetime | None = None,
    allow_demo_deployment: bool = False,
) -> int:
    validate_seed_environment(settings, allow_demo_deployment=allow_demo_deployment)
    catalogue = DemoCatalogue.model_validate(json.loads(catalogue_path.read_text(encoding="utf-8")))
    current_time = now or utc_now()
    if any(event.starts_at <= current_time for event in catalogue.events):
        raise ValueError(
            "Demo event dates are in the past; request approval to refresh the dataset."
        )

    inserted = 0
    try:
        for event in catalogue.events:
            values = event.model_dump(exclude={"city"})
            values["category"] = event.category.value
            values["starts_at"] = event.starts_at.astimezone(UTC)
            values["total_capacity"] = event.available_seats
            inserted_id = session.scalar(
                insert(Event)
                .values(**values)
                .on_conflict_do_nothing(index_elements=[Event.event_code])
                .returning(Event.id)
            )
            inserted += inserted_id is not None
        session.commit()
    except Exception:
        session.rollback()
        raise
    return inserted
