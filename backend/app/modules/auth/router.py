from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db_session
from app.modules.auth.models import User
from app.modules.auth.schemas import RegisterRequest, UserResponse
from app.modules.auth.service import RegistrationService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    session: Annotated[Session, Depends(get_db_session)],
) -> User:
    return RegistrationService(session).register(
        name=payload.name,
        email=payload.email,
        password=payload.password,
    )
