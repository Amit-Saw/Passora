from sqlalchemy.orm import Session

from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.security import hash_password, normalize_email


class RegistrationService:
    """Register new customer accounts."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._users = UserRepository(session)

    def register(self, *, name: str, email: str, password: str) -> User:
        user = User(
            name=name,
            email=normalize_email(email),
            password_hash=hash_password(password),
            role=UserRole.USER.value,
        )
        self._users.add(user)
        self._session.commit()
        return user
