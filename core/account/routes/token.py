from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from account.schemas import (
    AccessTokenVerifySchema,
    RefreshAccessTokenSchema,
    TokenPairSchema,
)
from account.services import TokenService
from dependencies.database import get_db

router = APIRouter(prefix="/account/token", tags=["token"])


@router.post("/refresh", response_model=TokenPairSchema)
def refresh_access_token(request: RefreshAccessTokenSchema, db: Session = Depends(get_db)):
    return TokenService.refresh_access_token(db, request.refresh_token)


@router.post("/verify")
def verify_access_token(request: AccessTokenVerifySchema, db: Session = Depends(get_db)):
    return TokenService.verify_access_token(db, request.access_token)
