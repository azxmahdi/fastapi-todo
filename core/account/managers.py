import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from account.models import RefreshTokenModel, UserModel
from config.settings import settings


class JWTManager:

    @staticmethod
    def create_access_token(user: UserModel, extra_payload: dict | None = None) -> str:
        now = datetime.now(UTC)
        payload = dict(extra_payload) if extra_payload else {}
        payload.update(
            {
                "sub": str(user.id),
                "exp": now + timedelta(seconds=settings.ACCESS_TOKEN_EXPIRATION),
                "iat": now,
                "jti": str(uuid.uuid4()),
                "token_type": "access",
            }
        )
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    @staticmethod
    def _create_refresh_token(user: UserModel) -> tuple[str, datetime]:
        now = datetime.now(UTC)
        expires_at = now + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRATION)
        payload = {
            "sub": str(user.id),
            "exp": expires_at,
            "iat": now,
            "jti": str(uuid.uuid4()),
            "token_type": "refresh",
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return token, expires_at

    @classmethod
    def create_tokens_for_user(
        cls, db: Session, user: UserModel, access_payload: dict | None = None, commit: bool = True
    ) -> dict:
        access_token = cls.create_access_token(user, access_payload)
        refresh_token, expires_at = cls._create_refresh_token(user)

        refresh_obj = RefreshTokenModel(
            user_id=user.id,
            expires_at=expires_at,
            token_hash=RefreshTokenModel.hash_token(refresh_token),
        )
        db.add(refresh_obj)
        if commit:
            db.commit()
            db.refresh(refresh_obj)
        else:
            db.flush()

        return {
            "access": access_token,
            "refresh": refresh_token,
            "token_type": "Bearer",
            "access_expires_in": settings.ACCESS_TOKEN_EXPIRATION,
            "refresh_expires_in": settings.REFRESH_TOKEN_EXPIRATION,
        }

    @staticmethod
    def verify_token(token: str, token_type_expected: str) -> dict:
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
            )
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.InvalidTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token: {exc}",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not payload.get("sub") or not payload.get("exp"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token is missing required claims (sub, exp)",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token_type = payload.get("token_type")
        if token_type != token_type_expected:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=(f"Invalid token type. Expected '{token_type_expected}', " f"got '{token_type}'."),
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    @staticmethod
    def logout(refresh_token: str, user: UserModel, db: Session) -> None:
        JWTManager.verify_token(refresh_token, "refresh")

        token_hash = RefreshTokenModel.hash_token(refresh_token)
        statement = select(RefreshTokenModel).where(
            RefreshTokenModel.token_hash == token_hash,
            RefreshTokenModel.user_id == user.id,
            RefreshTokenModel.revoked.is_(False),
        )
        refresh_obj = db.execute(statement).scalar_one_or_none()
        if refresh_obj:
            refresh_obj.revoked = True
            db.commit()
