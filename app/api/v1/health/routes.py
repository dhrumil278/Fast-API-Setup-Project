"""Health API routes."""

from fastapi import APIRouter

from app.api.v1.health.schema import HealthResponse, ReadyResponse
from app.common.responses import success_response

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=dict)
def health():
    """Health check."""
    return success_response(data=HealthResponse(status="ok"), message="OK")


@router.get("/ready", response_model=dict)
def ready():
    """Readiness (e.g. for k8s)."""
    return success_response(data=ReadyResponse(ready=True), message="OK")
