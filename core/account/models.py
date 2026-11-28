import hashlib

from passlib.context import CryptContext
from sqlalchemy import (
    TIMESTAMP,
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    func,
    text,
)
from sqlalchemy.orm import relationship

from common.models import BaseModel, TimestampedModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserModel(TimestampedModel):
    __tablename__ = "users"

    username = Column(String(250), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("true"))

    tasks = relationship("TaskModel", back_populates="user")
    tokens = relationship(
        "RefreshTokenModel",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str) -> bool:
        return pwd_context.verify(plain_password, self.password)

    def set_password(self, plain_password: str) -> None:
        self.password = self.hash_password(plain_password)

    def __repr__(self):
        return f"<UserModel(id={self.id}, username='{self.username}')>"


class RefreshTokenModel(BaseModel):
    __tablename__ = "refresh_tokens"

    token_hash = Column(String, nullable=False, unique=True, index=True)
    revoked = Column(Boolean, nullable=False, default=False, server_default=text("false"))
    last_used_at = Column(TIMESTAMP(timezone=True), nullable=True)
    expires_at = Column(TIMESTAMP(timezone=True), nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    user = relationship("UserModel", back_populates="tokens")

    @staticmethod
    def hash_token(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()
