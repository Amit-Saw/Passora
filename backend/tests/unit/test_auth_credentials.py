from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.models import User
from app.modules.auth.security import hash_password
from app.modules.auth.service import verify_credentials

pytestmark = pytest.mark.unit

PASSWORD = "correct horse battery staple"


def make_user(password_hash: str) -> User:
    return User(
        id=uuid4(),
        name="Amit",
        email="user@example.com",
        password_hash=password_hash,
        role="USER",
        created_at=datetime.now(UTC),
    )


def test_verify_credentials_accepts_matching_password() -> None:
    user = make_user(hash_password(PASSWORD))

    assert verify_credentials(user, PASSWORD) is user


def test_verify_credentials_rejects_incorrect_password() -> None:
    user = make_user(hash_password(PASSWORD))

    with pytest.raises(InvalidCredentials):
        verify_credentials(user, "incorrect horse battery staple")


def test_verify_credentials_rejects_unknown_account() -> None:
    with pytest.raises(InvalidCredentials):
        verify_credentials(None, PASSWORD)


def test_unknown_account_still_performs_password_verification(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import app.modules.auth.service as auth_service

    checked: list[tuple[str, str]] = []

    def check_password(password_hash: str, password: str) -> bool:
        checked.append((password_hash, password))
        return False

    monkeypatch.setattr(auth_service, "verify_password", check_password)
    with pytest.raises(InvalidCredentials):
        verify_credentials(None, PASSWORD)
    assert len(checked) == 1
    assert checked[0][0].startswith("$argon2id$")
    assert checked[0][1] == PASSWORD
