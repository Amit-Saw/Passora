from sqlalchemy.orm import Session

from app.modules.auth.models import User


class UserRepository:
    """Persistence operations for user accounts."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        self._session.add(user)
        return user
