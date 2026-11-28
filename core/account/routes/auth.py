from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from account.models import UserModel
from account.schemas import (
    LoginSchema,
    LogoutSchema,
    RegistrationSchema,
    TokenPairSchema,
)
from account.services import AuthService
from dependencies.auth import get_current_user
from dependencies.database import get_db

router = APIRouter(prefix="/account/auth", tags=["auth"])


@router.post(
    "/registration",
    response_model=TokenPairSchema,
    status_code=status.HTTP_201_CREATED,
)
def registration(request: RegistrationSchema, db: Session = Depends(get_db)):
    return AuthService.register_user(db, request)


@router.post("/login", response_model=TokenPairSchema)
def login(request: LoginSchema, db: Session = Depends(get_db)):
    return AuthService.login(db, request)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: LogoutSchema,
    auth_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    AuthService.logout(db, request.refresh_token, auth_user)
