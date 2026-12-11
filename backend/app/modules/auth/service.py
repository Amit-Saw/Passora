from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.auth.exceptions import EmailAlreadyExists
from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.security import hash_password, normalize_email


class RegistrationService:
    """Register new customer accounts."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._users = UserRepository(session)

    def register(self, *, name: str, email: str, password: str) -> User:
        normalized_email = normalize_email(email)
        if self._users.get_by_email(normalized_email) is not None:
            raise EmailAlreadyExists(normalized_email)

        user = User(
            name=name,
            email=normalized_email,
            password_hash=hash_password(password),
            role=UserRole.USER.value,
        )
        self._users.add(user)
        try:
            self._session.commit()
        except IntegrityError as error:
            self._session.rollback()
            if "uq_users_email" in str(error.orig):
                raise EmailAlreadyExists(normalized_email) from error
            raise
        return user
