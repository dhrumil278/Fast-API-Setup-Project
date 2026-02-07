from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health response body."""

    status: str = Field(..., description="Status")


class ReadyResponse(BaseModel):
    """Ready response body."""

    ready: bool = Field(..., description="Ready")
