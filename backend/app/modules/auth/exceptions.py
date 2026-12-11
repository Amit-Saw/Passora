class EmailAlreadyExists(Exception):
    """Raised when registration targets an existing normalized email."""


class InvalidCredentials(Exception):
    """Raised when login credentials do not identify a valid account."""


class AuthenticationError(Exception):
    """Base failure for requests without valid authentication."""

    code: str = "INVALID_TOKEN"
    message: str = "Authentication failed."


class AuthenticationRequired(AuthenticationError):
    code = "AUTHENTICATION_REQUIRED"
    message = "Authentication is required."


class InvalidToken(AuthenticationError):
    code = "INVALID_TOKEN"
    message = "The access token is invalid."


class TokenExpired(AuthenticationError):
    code = "TOKEN_EXPIRED"
    message = "The access token has expired."


class Forbidden(Exception):
    """Raised when the authenticated account lacks the required permission."""
