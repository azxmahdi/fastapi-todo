from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from account.managers import JWTManager
from account.models import RefreshTokenModel, UserModel
from account.schemas import LoginSchema, RegistrationSchema


class AuthService:
    @staticmethod
    def register_user(db: Session, request: RegistrationSchema) -> dict:
        statement = select(UserModel.id).where(UserModel.username == request.username)
        if db.execute(statement).scalar_one_or_none():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Username already exists")

        user_obj = UserModel(username=request.username)
        user_obj.set_password(request.password)
        db.add(user_obj)

        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Username already exists")

        result = JWTManager.create_tokens_for_user(db, user_obj, commit=False)
        db.commit()
        return result

    @staticmethod
    def authenticate_user(db: Session, request: LoginSchema) -> UserModel:
        statement = select(UserModel).where(UserModel.username == request.username)
        user_obj = db.execute(statement).scalar_one_or_none()

        if not (user_obj and user_obj.verify_password(request.password)):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Username or password is wrong",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user_obj.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is inactive",
            )
        return user_obj

    @classmethod
    def login(cls, db: Session, request: LoginSchema) -> dict:
        user_obj = cls.authenticate_user(db, request)
        return JWTManager.create_tokens_for_user(db, user_obj)

    @staticmethod
    def logout(db: Session, refresh_token: str, user: UserModel) -> None:
        JWTManager.logout(refresh_token, user, db)


class TokenService:
    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> dict:

        JWTManager.verify_token(refresh_token, "refresh")

        token_hash = RefreshTokenModel.hash_token(refresh_token)
        now = datetime.now(UTC)

        statement = (
            select(RefreshTokenModel)
            .where(
                RefreshTokenModel.token_hash == token_hash,
                RefreshTokenModel.revoked.is_(False),
                RefreshTokenModel.expires_at > now,
            )
            .with_for_update()
        )
        refresh_obj = db.execute(statement).scalar_one_or_none()

        if not refresh_obj:
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Token is invalid or expired",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = refresh_obj.user
        if user is None or not user.is_active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "User is inactive")

        refresh_obj.revoked = True
        refresh_obj.last_used_at = now

        result = JWTManager.create_tokens_for_user(db, user, commit=False)
        db.commit()
        return result

    @staticmethod
    def verify_access_token(db: Session, access_token: str) -> dict:
        payload = JWTManager.verify_token(access_token, "access")

        user = db.get(UserModel, int(payload["sub"]))
        if user is None:
            raise HTTPException(401, "User not found")
        if not user.is_active:
            raise HTTPException(403, "User is inactive")

        return {
            "sub": payload["sub"],
            "valid": True,
            "username": user.username,
        }
