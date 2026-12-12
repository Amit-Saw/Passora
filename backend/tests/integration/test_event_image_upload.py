from collections.abc import Callable, Iterator
from uuid import UUID

import pytest
from botocore.exceptions import ClientError
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.modules.events.models import Event
from app.modules.events.router import get_event_image_store

pytestmark = pytest.mark.integration

PNG = b"\x89PNG\r\n\x1a\n" + b"image-data"


class FakeImageStore:
    def __init__(self) -> None:
        self.objects: dict[str, tuple[bytes, str]] = {}

    def upload(self, key: str, content: bytes, content_type: str) -> None:
        self.objects[key] = content, content_type

    def signed_url(self, key: str) -> str:
        return f"https://example.invalid/private/{key}?signature=test"

    def delete(self, key: str) -> None:
        self.objects.pop(key, None)


@pytest.fixture
def image_store(auth_app: FastAPI) -> Iterator[FakeImageStore]:
    store = FakeImageStore()
    auth_app.dependency_overrides[get_event_image_store] = lambda: store
    try:
        yield store
    finally:
        auth_app.dependency_overrides.clear()


def test_admin_uploads_private_event_image_and_customer_can_retrieve_url(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    image_store: FakeImageStore,
) -> None:
    event = create_event_record()
    response = auth_client.put(
        f"/api/events/{event.id}/image",
        headers={
            **admin_headers,
            "Content-Type": "image/png",
            "X-Image-Alt": "Stage lights at the venue",
        },
        content=PNG,
    )

    assert response.status_code == 200
    assert response.json()["has_uploaded_image"] is True
    assert response.json()["image_alt"] == "Stage lights at the venue"
    assert response.json()["image_source"] == "Admin upload"
    key, (content, content_type) = next(iter(image_store.objects.items()))
    assert key.startswith(f"events/{event.id}/")
    assert content == PNG
    assert content_type == "image/png"

    url = auth_client.get(f"/api/events/{event.id}/image-url", headers=user_headers)
    assert url.status_code == 200
    assert url.json()["url"] == image_store.signed_url(key)
    event_response = auth_client.get(f"/api/events/{event.id}", headers=user_headers)
    assert event_response.json()["has_uploaded_image"] is True
    assert "image_object_key" not in event_response.json()


def test_only_admin_can_upload_and_invalid_images_are_rejected(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    image_store: FakeImageStore,
) -> None:
    event = create_event_record()
    path = f"/api/events/{event.id}/image"
    upload_headers = {"Content-Type": "image/png", "X-Image-Alt": "Image"}
    assert auth_client.put(path, headers=upload_headers, content=PNG).status_code == 401
    assert (
        auth_client.put(path, headers={**user_headers, **upload_headers}, content=PNG).status_code
        == 403
    )
    assert (
        auth_client.put(
            path,
            headers={**admin_headers, **upload_headers},
            content=b"<script>alert(1)</script>",
        ).status_code
        == 422
    )
    assert (
        auth_client.put(
            path,
            headers={**admin_headers, **upload_headers},
            content=PNG + b"x" * (5 * 1024 * 1024),
        ).status_code
        == 422
    )
    assert not image_store.objects
    assert (
        auth_client.get(f"/api/events/{event.id}/image-url", headers=admin_headers).status_code
        == 404
    )
    missing = UUID("00000000-0000-0000-0000-000000000001")
    assert (
        auth_client.put(
            f"/api/events/{missing}/image",
            headers={**admin_headers, **upload_headers},
            content=PNG,
        ).status_code
        == 404
    )


def test_replacing_an_image_removes_the_previous_private_object(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    image_store: FakeImageStore,
) -> None:
    event = create_event_record()
    headers = {**admin_headers, "Content-Type": "image/png", "X-Image-Alt": "Stage"}
    path = f"/api/events/{event.id}/image"
    assert auth_client.put(path, headers=headers, content=PNG).status_code == 200
    original_key = next(iter(image_store.objects))

    assert auth_client.put(path, headers=headers, content=PNG + b"new").status_code == 200
    assert original_key not in image_store.objects
    assert len(image_store.objects) == 1


def test_storage_failure_preserves_existing_event_and_hides_provider_error(
    auth_client: TestClient,
    admin_headers: dict[str, str],
    create_event_record: Callable[..., Event],
    image_store: FakeImageStore,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    event = create_event_record()

    def fail_upload(key: str, content: bytes, content_type: str) -> None:
        raise ClientError(
            {"Error": {"Code": "AccessDenied", "Message": "private storage details"}}, "PutObject"
        )

    monkeypatch.setattr(image_store, "upload", fail_upload)
    response = auth_client.put(
        f"/api/events/{event.id}/image",
        headers={**admin_headers, "Content-Type": "image/png", "X-Image-Alt": "Stage"},
        content=PNG,
    )

    assert response.status_code == 503
    assert "private storage details" not in response.text
    assert (
        auth_client.get(f"/api/events/{event.id}", headers=admin_headers).json()[
            "has_uploaded_image"
        ]
        is False
    )
