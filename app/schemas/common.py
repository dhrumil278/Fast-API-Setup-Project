"""Common Pydantic schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TimestampSchema(BaseModel):
    """Created/updated timestamps."""

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class IDSchema(BaseModel):
    """ID field."""

    id: str

    model_config = ConfigDict(from_attributes=True)
