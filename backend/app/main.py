from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import api_router
from app.core.config import Settings, get_settings
from app.core.database import create_engine_from_settings, create_session_factory
from app.core.error_handlers import (
    authentication_error_handler,
    booking_already_cancelled_handler,
    booking_not_found_handler,
    booking_ownership_required_handler,
    booking_value_limit_exceeded_handler,
    capacity_below_allocated_seats_handler,
    capacity_increase_not_allowed_handler,
    capacity_limit_exceeded_handler,
    email_already_exists_handler,
    event_already_started_handler,
    event_code_already_exists_handler,
    event_has_confirmed_bookings_handler,
    event_not_found_handler,
    forbidden_handler,
    http_exception_handler,
    idempotency_conflict_handler,
    insufficient_seats_handler,
    internal_error_handler,
    invalid_credentials_handler,
    invalid_date_range_handler,
    invalid_event_start_handler,
    invalid_price_range_handler,
    operational_error_handler,
    validation_exception_handler,
)
from app.core.health import api_health_router
from app.core.health import router as health_router
from app.core.observability import RequestContextMiddleware, configure_logging
from app.core.rate_limit import FixedWindowRateLimiter
from app.modules.auth.exceptions import (
    AuthenticationError,
    EmailAlreadyExists,
    Forbidden,
    InvalidCredentials,
)
from app.modules.bookings.exceptions import (
    BookingAlreadyCancelled,
    BookingNotFound,
    BookingOwnershipRequired,
    BookingValueLimitExceeded,
    EventAlreadyStarted,
    IdempotencyConflict,
    InsufficientSeats,
)
from app.modules.events.exceptions import (
    CapacityBelowAllocatedSeats,
    CapacityIncreaseNotAllowed,
    CapacityLimitExceeded,
    EventCodeAlreadyExists,
    EventHasConfirmedBookings,
    EventNotFound,
    InvalidDateRange,
    InvalidEventStart,
    InvalidPriceRange,
)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    yield
    application.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Compose the FastAPI application from validated settings."""
    resolved_settings = settings or get_settings()
    engine = create_engine_from_settings(resolved_settings)
    session_factory = create_session_factory(engine)
    if resolved_settings.structured_logging:
        configure_logging(resolved_settings.log_level)

    application = FastAPI(title="Passora API", version="0.1.0", lifespan=lifespan)
    application.state.settings = resolved_settings
    application.state.engine = engine
    application.state.session_factory = session_factory
    application.state.auth_rate_limiter = FixedWindowRateLimiter(
        max_keys=resolved_settings.rate_limit_max_keys
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Image-Alt"],
        expose_headers=["X-Request-ID", "X-Total-Count", "X-Page", "X-Page-Size", "X-Total-Pages"],
    )
    # Added after CORS so it is the outermost middleware and every response,
    # including CORS errors, carries a request identifier.
    application.add_middleware(
        RequestContextMiddleware,
        enabled=resolved_settings.request_id_enabled,
    )
    application.add_exception_handler(RequestValidationError, validation_exception_handler)
    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.add_exception_handler(OperationalError, operational_error_handler)
    application.add_exception_handler(Exception, internal_error_handler)
    application.add_exception_handler(EmailAlreadyExists, email_already_exists_handler)
    application.add_exception_handler(InvalidCredentials, invalid_credentials_handler)
    application.add_exception_handler(AuthenticationError, authentication_error_handler)
    application.add_exception_handler(Forbidden, forbidden_handler)
    application.add_exception_handler(InvalidEventStart, invalid_event_start_handler)
    application.add_exception_handler(EventCodeAlreadyExists, event_code_already_exists_handler)
    application.add_exception_handler(EventNotFound, event_not_found_handler)
    application.add_exception_handler(InvalidDateRange, invalid_date_range_handler)
    application.add_exception_handler(InvalidPriceRange, invalid_price_range_handler)
    application.add_exception_handler(
        EventHasConfirmedBookings, event_has_confirmed_bookings_handler
    )
    application.add_exception_handler(
        CapacityBelowAllocatedSeats, capacity_below_allocated_seats_handler
    )
    application.add_exception_handler(
        CapacityIncreaseNotAllowed, capacity_increase_not_allowed_handler
    )
    application.add_exception_handler(CapacityLimitExceeded, capacity_limit_exceeded_handler)
    application.add_exception_handler(EventAlreadyStarted, event_already_started_handler)
    application.add_exception_handler(InsufficientSeats, insufficient_seats_handler)
    application.add_exception_handler(
        BookingValueLimitExceeded, booking_value_limit_exceeded_handler
    )
    application.add_exception_handler(BookingNotFound, booking_not_found_handler)
    application.add_exception_handler(BookingOwnershipRequired, booking_ownership_required_handler)
    application.add_exception_handler(BookingAlreadyCancelled, booking_already_cancelled_handler)
    application.add_exception_handler(IdempotencyConflict, idempotency_conflict_handler)
    application.include_router(health_router)
    application.include_router(api_health_router)
    application.include_router(api_router)
    return application


app = create_app()
