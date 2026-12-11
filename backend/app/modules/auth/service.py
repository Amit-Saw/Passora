from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.db_errors import is_unique_constraint
from app.modules.auth.exceptions import EmailAlreadyExists, InvalidCredentials
from app.modules.auth.models import User, UserRole
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import RegisterRequest
from app.modules.auth.security import hash_password, normalize_email, verify_password

_DUMMY_PASSWORD_HASH = hash_password("passora-nonexistent-account-placeholder")


def verify_credentials(user: User | None, password: str) -> User:
    """Return the account for valid credentials or raise a generic failure."""
    password_hash = user.password_hash if user is not None else _DUMMY_PASSWORD_HASH
    matches = verify_password(password_hash, password)
    if user is None or not matches:
        raise InvalidCredentials
    return user


def _persist_account(
    session: Session,
    users: UserRepository,
    *,
    name: str,
    email: str,
    password: str,
    role: UserRole,
) -> User:
    """Persist one account, translating duplicate identities into a domain failure."""
    normalized_email = normalize_email(email)
    if users.get_by_email(normalized_email) is not None:
        raise EmailAlreadyExists(normalized_email)

    user = User(
        name=name,
        email=normalized_email,
        password_hash=hash_password(password),
        role=role.value,
    )
    users.add(user)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if is_unique_constraint(error, "uq_users_email"):
            raise EmailAlreadyExists(normalized_email) from error
        raise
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
        validated = RegisterRequest(name=name, email=email, password=password)
        return _persist_account(
            self._session,
            self._users,
            name=validated.name,
            email=validated.email,
            password=validated.password,
            role=UserRole.ADMIN,
        )


class RegistrationService:
    """Register new customer accounts."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self._users = UserRepository(session)

    def register(self, *, name: str, email: str, password: str) -> User:
        return _persist_account(
            self._session,
            self._users,
            name=name,
            email=email,
            password=password,
            role=UserRole.USER,
        )
