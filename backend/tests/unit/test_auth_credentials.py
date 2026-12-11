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
