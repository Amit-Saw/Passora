class EmailAlreadyExists(Exception):
    """Raised when registration targets an existing normalized email."""


class InvalidCredentials(Exception):
    """Raised when login credentials do not identify a valid account."""
