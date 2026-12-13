import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request

from app.modules.auth.exceptions import AuthenticationError
from app.modules.bookings.exceptions import IdempotencyConflict

logger = logging.getLogger(__name__)


async def operational_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Classify retryable PostgreSQL failures without disclosing database details."""
    if not isinstance(exc, OperationalError):
        raise exc
    sqlstate = getattr(exc.orig, "sqlstate", None)
    if sqlstate in {"40P01", "55P03", "57014"}:
        code, message, status_code = (
            "TRANSACTION_CONFLICT",
            "The operation is temporarily blocked; please retry.",
            503,
        )
    elif exc.connection_invalidated or (sqlstate and sqlstate.startswith("08")):
        code, message, status_code = (
            "SERVICE_UNAVAILABLE",
            "The service is temporarily unavailable.",
            503,
        )
    else:
        code, message, status_code = (
            "INTERNAL_ERROR",
            "An unexpected error occurred.",
            500,
        )
    logger.error("Database operation failed with SQLSTATE %s", sqlstate or "unknown")
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


async def internal_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a safe error and allow configured browser origins to see it."""
    logger.error("Unhandled backend error: %s", type(exc).__name__)
    origin = request.headers.get("origin")
    allowed_origins = request.app.state.settings.cors_allowed_origins
    headers: dict[str, str] = {}
    if origin is not None and origin in allowed_origins:
        headers = {"Access-Control-Allow-Origin": origin, "Vary": "Origin"}
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL_ERROR", "message": "An unexpected error occurred."}},
        headers=headers,
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Normalize framework route/method failures without exposing internal details."""
    if not isinstance(exc, StarletteHTTPException):
        raise exc
    code = {
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        429: "RATE_LIMIT_EXCEEDED",
    }.get(exc.status_code, "HTTP_ERROR")
    message = {
        404: "The requested resource is not available.",
        405: "The requested method is not allowed.",
        429: "Too many requests. Please try again later.",
    }.get(exc.status_code, "The request could not be completed.")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": code, "message": message}},
        headers=exc.headers,
    )


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Normalize FastAPI request validation errors into the standard error contract."""
    if not isinstance(exc, RequestValidationError):
        raise exc

    fields = [
        {
            "field": ".".join(str(part) for part in error["loc"] if part != "body") or "body",
            "message": error["msg"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "details": {"fields": fields},
            }
        },
    )


async def email_already_exists_handler(request: Request, exc: Exception) -> JSONResponse:
    """Translate duplicate normalized email registration into a conflict response."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "EMAIL_ALREADY_EXISTS",
                "message": "An account with this email already exists.",
            }
        },
    )


async def authentication_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 401 for missing, invalid, or expired authentication."""
    if not isinstance(exc, AuthenticationError):
        raise exc
    return JSONResponse(
        status_code=401,
        content={"error": {"code": exc.code, "message": exc.message}},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def invalid_event_start_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 when an event start time is not in the future."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_EVENT_START",
                "message": "Event start time must be a future timezone-aware instant.",
            }
        },
    )


async def event_code_already_exists_handler(request: Request, exc: Exception) -> JSONResponse:
    """Translate duplicate normalized event codes into a conflict response."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "EVENT_CODE_ALREADY_EXISTS",
                "message": "An event with this code already exists.",
            }
        },
    )


async def booking_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 404 for unknown bookings."""
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "BOOKING_NOT_FOUND",
                "message": "The requested booking is not available.",
            }
        },
    )


async def booking_ownership_required_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 403 when a booking operation is not owner-initiated."""
    return JSONResponse(
        status_code=403,
        content={
            "error": {
                "code": "BOOKING_OWNERSHIP_REQUIRED",
                "message": "Only the booking owner may perform this operation.",
            }
        },
    )


async def booking_already_cancelled_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 409 for repeated cancellation attempts."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "BOOKING_ALREADY_CANCELLED",
                "message": "The booking is already cancelled.",
            }
        },
    )


async def event_already_started_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 409 when a booking targets a started event."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "EVENT_ALREADY_STARTED",
                "message": "The event has already started.",
            }
        },
    )


async def insufficient_seats_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 409 with the observed seat availability."""
    from app.modules.bookings.exceptions import InsufficientSeats

    details = None
    if isinstance(exc, InsufficientSeats):
        details = {
            "requested_tickets": exc.requested,
            "available_seats": exc.available,
        }
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "INSUFFICIENT_SEATS",
                "message": "The requested number of tickets is unavailable.",
                "details": details,
            }
        },
    )


async def booking_value_limit_exceeded_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 when a booking total exceeds monetary limits."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "BOOKING_VALUE_LIMIT_EXCEEDED",
                "message": "The booking value exceeds the supported limit.",
            }
        },
    )


async def event_has_confirmed_bookings_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 409 for operations blocked by confirmed bookings."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "EVENT_HAS_CONFIRMED_BOOKINGS",
                "message": "The event has confirmed bookings.",
            }
        },
    )


async def capacity_below_allocated_seats_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 409 when capacity would invalidate allocations."""
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "CAPACITY_BELOW_ALLOCATED_SEATS",
                "message": "Capacity cannot be reduced below allocated seats.",
            }
        },
    )


async def capacity_increase_not_allowed_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 when capacity is increased outside add-seats."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "CAPACITY_INCREASE_NOT_ALLOWED",
                "message": "Capacity increases require the add-seats operation.",
            }
        },
    )


async def capacity_limit_exceeded_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 when the approved event capacity would be exceeded."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "CAPACITY_LIMIT_EXCEEDED",
                "message": "The event capacity exceeds the supported limit.",
            }
        },
    )


async def invalid_date_range_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 for inverted search date ranges."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_DATE_RANGE",
                "message": "The start date must not be after the end date.",
            }
        },
    )


async def invalid_price_range_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 422 for inverted search price ranges."""
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "INVALID_PRICE_RANGE",
                "message": "The minimum price must not exceed the maximum price.",
            }
        },
    )


async def event_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 404 for unknown or archived events."""
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "EVENT_NOT_FOUND",
                "message": "The requested event is not available.",
            }
        },
    )


async def forbidden_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return a standardized 403 when the current role is insufficient."""
    return JSONResponse(
        status_code=403,
        content={
            "error": {
                "code": "FORBIDDEN",
                "message": "Insufficient permissions.",
            }
        },
    )


async def invalid_credentials_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return the same generic authentication failure for all invalid logins."""
    return JSONResponse(
        status_code=401,
        content={
            "error": {
                "code": "INVALID_CREDENTIALS",
                "message": "Invalid email or password.",
            }
        },
        headers={"WWW-Authenticate": "Bearer"},
    )


async def idempotency_conflict_handler(request: Request, exc: Exception) -> JSONResponse:
    """Report key reuse for a different booking intent without internal details."""
    if not isinstance(exc, IdempotencyConflict):
        raise exc
    return JSONResponse(
        status_code=409,
        content={
            "error": {
                "code": "IDEMPOTENCY_CONFLICT",
                "message": "This idempotency key was already used for a different request.",
            }
        },
    )
