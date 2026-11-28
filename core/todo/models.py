from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, text
from sqlalchemy.orm import relationship

from common.models import TimestampedModel


class TaskModel(TimestampedModel):
    __tablename__ = "tasks"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    is_completed = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    user = relationship("UserModel", back_populates="tasks")
