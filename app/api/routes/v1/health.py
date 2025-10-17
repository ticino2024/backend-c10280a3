"""Health check endpoints."""

from fastapi import APIRouter
from datetime import datetime

from app.schemas.common import HealthResponse
from app.core.config import settings


router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API is running",
    tags=["Health"]
)
async def health_check() -> HealthResponse:
    """Health check endpoint.
    
    Returns:
        Health status
    """
    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        timestamp=datetime.utcnow()
    )
