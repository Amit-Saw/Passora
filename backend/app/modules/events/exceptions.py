class InvalidEventStart(Exception):
    """Raised when an event start time is not a valid future instant."""


class EventCodeAlreadyExists(Exception):
    """Raised when an event code is already reserved by a persisted event."""


class EventNotFound(Exception):
    """Raised when an event is unknown or archived."""
