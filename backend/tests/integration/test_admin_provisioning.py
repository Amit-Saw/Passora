import pytest
from sqlalchemy import Engine, text

from app.cli import main
from app.core.config import Settings
from app.modules.auth.security import verify_password

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def test_cli_provisions_admin(
    integration_settings: Settings,
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = integration_settings.model_copy(
        update={"database_url": integration_settings.test_database_url}
    )
    monkeypatch.setenv("PASSORA_ADMIN_PASSWORD", PASSWORD)

    exit_code = main(
        ["create-admin", "--name", "Amit", "--email", " Admin@Example.com "],
        settings=settings,
    )

    assert exit_code == 0
    with test_engine.connect() as connection:
        row = (
            connection.execute(text("SELECT name, email, role, password_hash FROM users"))
            .mappings()
            .one()
        )
    assert row["name"] == "Amit"
    assert row["email"] == "admin@example.com"
    assert row["role"] == "ADMIN"
    assert row["password_hash"] != PASSWORD
    assert row["password_hash"].startswith("$argon2id$")
    assert verify_password(row["password_hash"], PASSWORD) is True

    captured = capsys.readouterr()
    assert PASSWORD not in captured.out
    assert PASSWORD not in captured.err
