"""Base ORM model."""

from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.sqlite import CHAR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.sql import expression

from app.utils.datetime import utc_now


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    type_annotation_map = {
        datetime: DateTime(timezone=True),
    }


class TimestampMixin:
    """Mixin for created_at / updated_at."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        server_default=func.now(),
    )


class StatusMixin:
    """Active / deleted flags."""

    is_active: Mapped[bool] = mapped_column(
        default=True,
        server_default=expression.true(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Soft delete support."""

    is_deleted: Mapped[bool] = mapped_column(
        default=False,
        server_default=expression.false(),
        nullable=False,
        index=True,
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    deleted_by: Mapped[str | None] = mapped_column(
        CHAR(36),
        nullable=True,
    )


class AuditMixin:
    """Audit trail fields."""

    created_by: Mapped[str | None] = mapped_column(
        CHAR(36),
        nullable=True,
    )

    updated_by: Mapped[str | None] = mapped_column(
        CHAR(36),
        nullable=True,
    )


def gen_uuid() -> str:
    """Generate UUID string for primary key."""
    return str(uuid4())


class UUIDPrimaryKeyMixin:
    """Mixin for UUID primary key."""

    id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=gen_uuid,
    )
