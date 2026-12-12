import pytest

from app.core.safety import (
    ProductionTargetRefused,
    database_target,
    is_local_database,
    require_disposable_test_database,
    require_local_database_target,
    require_safe_database_target,
)

pytestmark = pytest.mark.unit

LOCAL_URL = "postgresql+psycopg://passora_test:test_password@localhost:5433/passora_test"
REMOTE_URL = "postgresql+psycopg://owner:secret@production.invalid/neondb"


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1", "[::1]"])
def test_database_target_accepts_loopback_hosts(host: str) -> None:
    url = f"postgresql+psycopg://passora_test:test_password@{host}:5433/passora_test"

    assert database_target(url) == "local"
    assert is_local_database(url) is True


def test_database_target_treats_remote_hosts_as_production() -> None:
    assert database_target(REMOTE_URL) == "remote"
    assert is_local_database(REMOTE_URL) is False


def test_local_migration_does_not_require_production_approval() -> None:
    require_safe_database_target(LOCAL_URL, "migration", environ={})


def test_remote_migration_requires_explicit_approval() -> None:
    with pytest.raises(ProductionTargetRefused, match="ALLOW_PRODUCTION_MIGRATIONS=true"):
        require_safe_database_target(REMOTE_URL, "migration", environ={})


def test_remote_migration_error_does_not_expose_credentials() -> None:
    with pytest.raises(ProductionTargetRefused) as error:
        require_safe_database_target(REMOTE_URL, "migration", environ={})

    assert "owner:secret" not in str(error.value)


def test_remote_migration_accepts_explicit_true_approval() -> None:
    require_safe_database_target(
        REMOTE_URL,
        "migration",
        environ={"ALLOW_PRODUCTION_MIGRATIONS": " TRUE "},
    )


def test_remote_cleanup_requires_its_own_approval() -> None:
    with pytest.raises(ProductionTargetRefused, match="ALLOW_PRODUCTION_CLEANUP=true"):
        require_safe_database_target(REMOTE_URL, "cleanup", environ={})

    require_safe_database_target(
        REMOTE_URL,
        "cleanup",
        environ={"ALLOW_PRODUCTION_CLEANUP": "true"},
    )


def test_remote_destructive_operation_requires_its_own_approval() -> None:
    with pytest.raises(ProductionTargetRefused, match="ALLOW_PRODUCTION_DESTRUCTIVE=true"):
        require_safe_database_target(REMOTE_URL, "destructive", environ={})

    require_safe_database_target(
        REMOTE_URL,
        "destructive",
        environ={"ALLOW_PRODUCTION_DESTRUCTIVE": "true"},
    )


def test_approval_requires_exact_true_value() -> None:
    with pytest.raises(ProductionTargetRefused):
        require_safe_database_target(
            REMOTE_URL,
            "migration",
            environ={"ALLOW_PRODUCTION_MIGRATIONS": "1"},
        )


def test_seed_always_refuses_remote_targets_even_with_unrelated_approval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ALLOW_PRODUCTION_SEED", "true")

    with pytest.raises(ProductionTargetRefused, match="production"):
        require_local_database_target(REMOTE_URL, "seed")


def test_disposable_cleanup_requires_test_environment() -> None:
    with pytest.raises(ProductionTargetRefused, match="APP_ENV=test"):
        require_disposable_test_database(LOCAL_URL, "development", environ={})


def test_disposable_cleanup_requires_local_database() -> None:
    with pytest.raises(ProductionTargetRefused, match="non-local"):
        require_disposable_test_database(REMOTE_URL, "test", environ={})


def test_disposable_cleanup_requires_test_database_name() -> None:
    with pytest.raises(ProductionTargetRefused, match="disposable"):
        require_disposable_test_database(
            "postgresql+psycopg://passora_dev:dev_password@localhost:5432/passora",
            "test",
            environ={},
        )


def test_disposable_cleanup_accepts_local_test_database() -> None:
    require_disposable_test_database(LOCAL_URL, "test", environ={})
