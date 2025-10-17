"""Shared API dependencies."""

from fastapi import Request, HTTPException, status
from datetime import datetime
import redis.asyncio as redis
from typing import Optional

from app.core.config import settings


# Redis client for rate limiting
redis_client: Optional[redis.Redis] = None


async def get_redis_client() -> redis.Redis:
    """Get Redis client.
    
    Returns:
        Redis client
    """
    global redis_client
    if redis_client is None:
        redis_client = await redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    return redis_client


async def rate_limit_check(request: Request) -> None:
    """Rate limiting middleware.
    
    Args:
        request: HTTP request
        
    Raises:
        HTTPException: If rate limit exceeded
    """
    if not settings.RATE_LIMIT_ENABLED:
        return
    
    try:
        client = await get_redis_client()
        
        # Get client identifier (IP address)
        client_id = request.client.host
        
        # Create rate limit key
        key = f"rate_limit:{client_id}:{datetime.utcnow().strftime('%Y-%m-%d-%H-%M')}"
        
        # Get current count
        current = await client.get(key)
        current_count = int(current) if current else 0
        
        # Check if limit exceeded
        if current_count >= settings.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later."
            )
        
        # Increment counter
        pipe = client.pipeline()
        await pipe.incr(key)
        await pipe.expire(key, 60)  # Expire after 60 seconds
        await pipe.execute()
        
    except HTTPException:
        raise
    except Exception:
        # If Redis is not available, allow the request
        pass
