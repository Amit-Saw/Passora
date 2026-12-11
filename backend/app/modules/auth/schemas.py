import re
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator

from app.modules.auth.models import UserRole
from app.modules.auth.security import normalize_email

EMAIL_MAX_LENGTH = 254
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_email_input(value: object) -> object:
    """Apply normalization before checking the persisted email length."""
    return normalize_email(value) if isinstance(value, str) else value


NormalizedEmail = Annotated[str, BeforeValidator(normalize_email_input)]


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    email: NormalizedEmail = Field(min_length=1, max_length=EMAIL_MAX_LENGTH)
    password: str = Field(min_length=15, max_length=128)

    @field_validator("name")
    @classmethod
    def require_non_blank_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Name must not be blank.")
        return value.strip()

    @field_validator("email")
    @classmethod
    def require_valid_email(cls, value: str) -> str:
        normalized = normalize_email(value)
        if len(normalized) > EMAIL_MAX_LENGTH or not EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Email must be a valid address.")
        return value


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: NormalizedEmail = Field(min_length=1, max_length=EMAIL_MAX_LENGTH)
    password: str = Field(min_length=1)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    role: UserRole
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserResponse
