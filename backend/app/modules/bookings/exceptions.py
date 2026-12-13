from uuid import UUID


class EventAlreadyStarted(Exception):
    """Raised when booking targets an event that has already started."""

    def __init__(self, event_id: UUID) -> None:
        self.event_id = event_id
        super().__init__(str(event_id))


class InsufficientSeats(Exception):
    """Raised when requested tickets exceed the current availability."""

    def __init__(self, requested: int, available: int) -> None:
        self.requested = requested
        self.available = available
        super().__init__(f"requested={requested} available={available}")


class BookingValueLimitExceeded(Exception):
    """Raised when a booking total exceeds the supported monetary range."""


class BookingNotFound(Exception):
    """Raised when a booking identifier does not resolve to a persisted booking."""

    def __init__(self, booking_id: UUID) -> None:
        self.booking_id = booking_id
        super().__init__(str(booking_id))


class BookingOwnershipRequired(Exception):
    """Raised when a booking operation is attempted by a non-owner."""

    def __init__(self, booking_id: UUID) -> None:
        self.booking_id = booking_id
        super().__init__(str(booking_id))


class IdempotencyConflict(Exception):
    """Raised when one idempotency key is reused for a different booking intent."""

    def __init__(self, booking_id: UUID) -> None:
        self.booking_id = booking_id
        super().__init__(str(booking_id))


class BookingAlreadyCancelled(Exception):
    """Raised when a cancellation targets a booking that is not confirmed."""

    def __init__(self, booking_id: UUID) -> None:
        self.booking_id = booking_id
        super().__init__(str(booking_id))
