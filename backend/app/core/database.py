from sqlalchemy import Engine, MetaData, create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import Settings

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Shared declarative metadata for ORM models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def create_engine_from_settings(settings: Settings) -> Engine:
    """Create the process database engine from validated settings."""
    return create_engine(settings.database_url, pool_pre_ping=True)


def _database_identity(url: URL) -> tuple[str, int, str | None]:
    """Identify the database independently of Neon's pooled hostname suffix."""
    host = (url.host or "").lower().replace("-pooler.", ".", 1)
    return host, url.port or 5432, url.database


def migration_database_url(settings: Settings) -> str:
    """Select the migration connection without crossing database boundaries.

    The direct Neon URL is only used when it identifies the same database as the
    primary URL. This prevents a stale `.env` direct URL from redirecting a local
    or explicitly overridden migration to production.
    """
    if settings.app_env == "test":
        if settings.test_database_url is None:
            raise ValueError("TEST_DATABASE_URL is required for test migrations")
        return settings.test_database_url
    if settings.database_url_unpooled and _database_identity(
        make_url(settings.database_url)
    ) == _database_identity(make_url(settings.database_url_unpooled)):
        return settings.database_url_unpooled
    return settings.database_url


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create the shared session factory with the approved session options."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
