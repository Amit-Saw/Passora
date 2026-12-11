class InvalidEventStart(Exception):
    """Raised when an event start time is not a valid future instant."""


class EventCodeAlreadyExists(Exception):
    """Raised when an event code is already reserved by a persisted event."""


class EventNotFound(Exception):
    """Raised when an event is unknown or archived."""


class EventHasConfirmedBookings(Exception):
    """Raised when an operation is prohibited while confirmed bookings exist."""


class CapacityBelowAllocatedSeats(Exception):
    """Raised when capacity would drop below already allocated seats."""


class CapacityIncreaseNotAllowed(Exception):
    """Raised when capacity is increased outside the add-seats operation."""


class CapacityLimitExceeded(Exception):
    """Raised when an addition exceeds the approved maximum event capacity."""


class InvalidDateRange(Exception):
    """Raised when a search start-time lower bound exceeds its upper bound."""


class InvalidPriceRange(Exception):
    """Raised when a search price lower bound exceeds its upper bound."""
