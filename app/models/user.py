"""User ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING, List

from pydantic import ConfigDict
from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import (
    AuditMixin,
    Base,
    SoftDeleteMixin,
    StatusMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from app.common.enums import UserStatus


if TYPE_CHECKING:
    from app.models.user_sessions import UserSessions


class User(
    Base, UUIDPrimaryKeyMixin, TimestampMixin, StatusMixin, SoftDeleteMixin, AuditMixin
):
    """User model."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.PENDING, nullable=False, index=True
    )
    email_verification_token: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # relationships
    user_sessions: Mapped[List["UserSessions"]] = relationship(back_populates="user")

    model_config = ConfigDict(from_attributes=True)
