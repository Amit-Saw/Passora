from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.auth.exceptions import EmailAlreadyExists, InvalidCredentials
from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.security import hash_password, normalize_email, verify_password


def verify_credentials(user: User | None, password: str) -> User:
    """Return the account for valid credentials or raise a generic failure."""
    if user is None or not verify_password(user.password_hash, password):
        raise InvalidCredentials
    return user


class AuthenticationService:
    """Authenticate existing accounts and issue access tokens."""

    def __init__(self, session: Session) -> None:
        self._users = UserRepository(session)

    def authenticate(self, *, email: str, password: str) -> User:
        user = self._users.get_by_email(normalize_email(email))
        return verify_credentials(user, password)


class AdminProvisioningService:
    """Provision administrator accounts through a trusted CLI operation."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._users = UserRepository(session)

    def provision(self, *, name: str, email: str, password: str) -> User:
        user = User(
            name=name.strip(),
            email=normalize_email(email),
            password_hash=hash_password(password),
            role=UserRole.ADMIN.value,
        )
        self._users.add(user)
        self._session.commit()
        return user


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
