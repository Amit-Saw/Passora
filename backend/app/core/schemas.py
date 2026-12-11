from typing import Any

from pydantic import BaseModel


class ErrorInfo(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | None = None


class ErrorResponse(BaseModel):
    error: ErrorInfo


def error_responses(*statuses: int) -> dict[int | str, dict[str, Any]]:
    """Document the shared runtime error envelope for an API operation."""
    return {status: {"model": ErrorResponse} for status in (*statuses, 500, 503)}
