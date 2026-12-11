import pytest

from app.modules.auth.security import hash_password, normalize_email, verify_password

pytestmark = pytest.mark.unit

PASSWORD = "correct horse battery staple"


def test_normalize_email_trims_surrounding_whitespace_and_lowercases() -> None:
    assert normalize_email("  User@Example.COM \t") == "user@example.com"


def test_hash_password_produces_argon2id_hash_that_verifies() -> None:
    password_hash = hash_password(PASSWORD)

    assert password_hash.startswith("$argon2id$")
    assert password_hash != PASSWORD
    assert verify_password(password_hash, PASSWORD) is True


def test_hash_password_uses_a_fresh_salt_for_each_hash() -> None:
    assert hash_password(PASSWORD) != hash_password(PASSWORD)


def test_verify_password_rejects_incorrect_password() -> None:
    password_hash = hash_password(PASSWORD)

    assert verify_password(password_hash, "incorrect horse battery staple") is False
