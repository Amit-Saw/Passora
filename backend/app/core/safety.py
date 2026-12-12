"""Explicit guards for operations that can affect non-local databases."""

import os
from collections.abc import Mapping
from typing import Literal

from sqlalchemy.engine import make_url

Operation = Literal["migration", "cleanup", "destructive"]
DatabaseTarget = Literal["local", "remote"]

LOCAL_DATABASE_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
PRODUCTION_APPROVALS: dict[Operation, str] = {
    "migration": "ALLOW_PRODUCTION_MIGRATIONS",
    "cleanup": "ALLOW_PRODUCTION_CLEANUP",
    "destructive": "ALLOW_PRODUCTION_DESTRUCTIVE",
}


class ProductionTargetRefused(ValueError):
    """Raised when an operation targets a non-local database without approval."""


def database_target(url: str) -> DatabaseTarget:
    """Classify a database URL as local or non-local without exposing credentials."""
    host = (make_url(url).host or "").strip().lower()
    return "local" if host in LOCAL_DATABASE_HOSTS else "remote"


def is_local_database(url: str) -> bool:
    return database_target(url) == "local"


def require_local_database_target(
    url: str,
    operation: str,
    *,
    detail: str | None = None,
) -> None:
    """Refuse an operation unless it targets loopback Postgres."""
    if is_local_database(url):
        return
    raise ProductionTargetRefused(
        detail
        or (
            f"Refusing {operation} against a non-local database; production targets "
            "require a separate approved procedure."
        )
    )


def has_production_approval(
    operation: Operation,
    *,
    environ: Mapping[str, str] | None = None,
) -> bool:
    environment = os.environ if environ is None else environ
    return environment.get(PRODUCTION_APPROVALS[operation], "").strip().lower() == "true"


def require_safe_database_target(
    url: str,
    operation: Operation,
    *,
    environ: Mapping[str, str] | None = None,
) -> None:
    """Require an explicit approval variable before writing to a remote database."""
    if is_local_database(url):
        return
    approval = PRODUCTION_APPROVALS[operation]
    if has_production_approval(operation, environ=environ):
        return
    raise ProductionTargetRefused(
        f"Refusing {operation} against a non-local database without {approval}=true."
    )


def require_disposable_test_database(
    url: str,
    app_env: str,
    *,
    environ: Mapping[str, str] | None = None,
) -> None:
    """Refuse destructive test cleanup unless the target is unambiguously disposable."""
    if app_env != "test":
        raise ProductionTargetRefused("Refusing cleanup outside APP_ENV=test.")
    if not is_local_database(url):
        raise ProductionTargetRefused("Refusing cleanup against a non-local database.")
    database = (make_url(url).database or "").strip().lower()
    if "test" not in database:
        raise ProductionTargetRefused(
            "Refusing cleanup because the test database name is not explicitly disposable."
        )
    require_safe_database_target(url, "cleanup", environ=environ)
