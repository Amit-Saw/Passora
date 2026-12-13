"""Public operational health endpoint."""

import logging

from fastapi import APIRouter, Request, Response, status
from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)

router = APIRouter(tags=["operations"])


def database_is_ready(engine: Engine) -> bool:
    """Confirm database connectivity with a bounded lightweight query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as error:  # Fail closed for any dependency error.
        logger.warning("Database readiness check failed: %s", type(error).__name__)
        return False
    return True


@router.get("/health", summary="Application and database readiness")
def health(request: Request, response: Response) -> dict[str, str]:
    """Report readiness without exposing configuration or exception details."""
    if not database_is_ready(request.app.state.engine):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable"}
    return {"status": "ok"}


api_health_router = APIRouter(prefix="/api/health", tags=["operations"])


@api_health_router.get("/live", summary="Application liveness")
def liveness() -> dict[str, str]:
    """Report that the process can respond, independently of dependencies."""
    return {"status": "ok"}


@api_health_router.get("/ready", summary="Application readiness")
def readiness(request: Request, response: Response) -> dict[str, object]:
    """Verify database connectivity without exposing configuration details."""
    if not database_is_ready(request.app.state.engine):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "error": {
                "code": "SERVICE_NOT_READY",
                "message": "The service is temporarily unavailable.",
            }
        }
    return {"status": "ready"}
