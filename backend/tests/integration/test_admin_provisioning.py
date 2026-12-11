import pytest
from sqlalchemy import Engine, text

from app.cli import main
from app.core.config import Settings
from app.modules.auth.security import verify_password

pytestmark = pytest.mark.integration

PASSWORD = "correct horse battery staple"


def make_cli_settings(integration_settings: Settings) -> Settings:
    return integration_settings.model_copy(
        update={"database_url": integration_settings.test_database_url}
    )


def count_users(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM users")).scalar_one())


def provision(
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    *,
    name: str = "Amit",
    email: str = "admin@example.com",
    password: str = PASSWORD,
) -> int:
    monkeypatch.setenv("PASSORA_ADMIN_PASSWORD", password)
    return main(["create-admin", "--name", name, "--email", email], settings=settings)


def test_cli_provisions_admin(
    integration_settings: Settings,
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = make_cli_settings(integration_settings)

    exit_code = provision(
        settings, monkeypatch, email=" Admin@Example.com "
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


def test_cli_rejects_duplicate_admin_email(
    integration_settings: Settings,
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = make_cli_settings(integration_settings)
    assert provision(settings, monkeypatch) == 0

    exit_code = provision(settings, monkeypatch, email=" ADMIN@example.com ")

    assert exit_code == 1
    assert "already exists" in capsys.readouterr().err
    assert count_users(test_engine) == 1


@pytest.mark.parametrize("password", ["too-short", "a" * 129])
def test_cli_rejects_invalid_password(
    integration_settings: Settings,
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    password: str,
) -> None:
    settings = make_cli_settings(integration_settings)

    exit_code = provision(settings, monkeypatch, password=password)

    assert exit_code == 1
    assert capsys.readouterr().err
    assert count_users(test_engine) == 0


def test_cli_rejects_invalid_email(
    integration_settings: Settings,
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    settings = make_cli_settings(integration_settings)

    exit_code = provision(settings, monkeypatch, email="not-an-email")

    assert exit_code == 1
    assert capsys.readouterr().err
    assert count_users(test_engine) == 0


def test_cli_does_not_accept_password_argument(
    integration_settings: Settings, clean_users: None
) -> None:
    settings = make_cli_settings(integration_settings)

    with pytest.raises(SystemExit) as exit_info:
        main(
            [
                "create-admin",
                "--name",
                "Amit",
                "--email",
                "admin@example.com",
                "--password",
                PASSWORD,
            ],
            settings=settings,
        )

    assert exit_info.value.code == 2
