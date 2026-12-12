"""Public operational health endpoint."""

import logging
import re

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
        detail = re.sub(r"postgres(ql)?(\+psycopg)?://\S+", "<database-url-redacted>", str(error))
        logger.warning(
            "Database readiness check failed: %s: %s", type(error).__name__, detail[:400]
        )
        return False
    return True


@router.get("/health", summary="Application and database readiness")
def health(request: Request, response: Response) -> dict[str, str]:
    """Report readiness without exposing configuration or exception details."""
    if not database_is_ready(request.app.state.engine):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable"}
    return {"status": "ok"}
