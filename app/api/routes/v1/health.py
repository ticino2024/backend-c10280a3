"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.utils.redis_client import redis_client
from app.schemas.common import MessageResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=MessageResponse,
    summary="Health check",
    description="Check if the API is running",
    tags=["Health"]
)
async def health_check():
    """Health check endpoint."""
    return MessageResponse(message="OK")


@router.get(
    "/health/db",
    response_model=MessageResponse,
    summary="Database health check",
    description="Check if the database is accessible",
    tags=["Health"]
)
async def database_health_check(db: AsyncSession = Depends(get_db)):
    """Database health check endpoint."""
    try:
        # Execute a simple query
        await db.execute(text("SELECT 1"))
        return MessageResponse(message="Database is healthy")
    except Exception as e:
        return MessageResponse(message=f"Database is unhealthy: {str(e)}")


@router.get(
    "/health/redis",
    response_model=MessageResponse,
    summary="Redis health check",
    description="Check if Redis is accessible",
    tags=["Health"]
)
async def redis_health_check():
    """Redis health check endpoint."""
    try:
        # Test Redis connection
        await redis_client.set("health_check", "ok", expire=10)
        value = await redis_client.get("health_check")
        if value == "ok":
            return MessageResponse(message="Redis is healthy")
        else:
            return MessageResponse(message="Redis is unhealthy")
    except Exception as e:
        return MessageResponse(message=f"Redis is unhealthy: {str(e)}")
