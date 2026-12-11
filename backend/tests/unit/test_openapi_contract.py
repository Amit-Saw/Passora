import pytest

from app.main import app

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "method, path, expected",
    [
        ("post", "/api/auth/register", {201, 409, 422}),
        ("post", "/api/auth/login", {200, 401, 422}),
        ("get", "/api/auth/me", {200, 401}),
        ("get", "/api/events", {200, 401}),
        ("get", "/api/events/search", {200, 401, 422}),
        ("get", "/api/events/{event_id}", {200, 401, 404, 422}),
        ("post", "/api/events", {201, 401, 403, 409, 422}),
        ("put", "/api/events/{event_id}", {200, 401, 403, 404, 409, 422}),
        ("delete", "/api/events/{event_id}", {204, 401, 403, 404, 409, 422}),
        ("post", "/api/events/{event_id}/add-seats", {200, 401, 403, 404, 422}),
        ("get", "/api/admin/events", {200, 401, 403}),
        ("post", "/api/events/{event_id}/book", {201, 401, 404, 409, 422}),
        ("get", "/api/bookings/me", {200, 401}),
        ("post", "/api/bookings/{booking_id}/cancel", {200, 401, 403, 404, 409, 422}),
    ],
)
def test_p0_openapi_documents_applicable_statuses_and_error_schema(
    method: str, path: str, expected: set[int]
) -> None:
    operation = app.openapi()["paths"][path][method]
    expected = expected | {500, 503}
    assert expected <= {int(status) for status in operation["responses"]}
    for status in expected:
        if status < 400:
            continue
        schema = operation["responses"][str(status)]["content"]["application/json"]["schema"]
        assert schema == {"$ref": "#/components/schemas/ErrorResponse"}
