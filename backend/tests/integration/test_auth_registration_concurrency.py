import threading

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.orm import Session

from app.modules.auth.exceptions import EmailAlreadyExists
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.service import RegistrationService

pytestmark = [pytest.mark.integration, pytest.mark.concurrency]

PASSWORD = "correct horse battery staple"


def test_concurrent_duplicate_registration_persists_at_most_one(
    test_engine: Engine,
    clean_users: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    barrier = threading.Barrier(2, timeout=10)
    original_get_by_email = UserRepository.get_by_email

    def synchronized_get_by_email(self: UserRepository, email: str) -> User | None:
        result = original_get_by_email(self, email)
        barrier.wait()
        return result

    monkeypatch.setattr(UserRepository, "get_by_email", synchronized_get_by_email)

    outcomes: list[str] = []
    outcomes_lock = threading.Lock()

    def attempt() -> None:
        with Session(test_engine, autoflush=False, expire_on_commit=False) as session:
            try:
                RegistrationService(session).register(
                    name="Amit", email="race@example.com", password=PASSWORD
                )
                outcome = "created"
            except EmailAlreadyExists:
                outcome = "conflict"
            with outcomes_lock:
                outcomes.append(outcome)

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=20)

    assert not any(thread.is_alive() for thread in threads)
    assert sorted(outcomes) == ["conflict", "created"]
    with test_engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM users")).scalar_one() == 1
