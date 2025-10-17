"""Redis client for caching and session storage."""

import redis.asyncio as redis
from typing import Optional
import json

from app.core.config import settings


class RedisClient:
    """Redis client wrapper for caching operations."""
    
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        self.redis = await redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from Redis."""
        if not self.redis:
            return None
        return await self.redis.get(key)
    
    async def set(self, key: str, value: str, expire: int = 300) -> bool:
        """Set value in Redis with expiration."""
        if not self.redis:
            return False
        await self.redis.set(key, value, ex=expire)
        return True
    
    async def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        if not self.redis:
            return False
        await self.redis.delete(key)
        return True
    
    async def get_json(self, key: str) -> Optional[dict]:
        """Get JSON value from Redis."""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(self, key: str, value: dict, expire: int = 300) -> bool:
        """Set JSON value in Redis."""
        return await self.set(key, json.dumps(value), expire)
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment a key's value."""
        if not self.redis:
            return 0
        return await self.redis.incrby(key, amount)
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration on a key."""
        if not self.redis:
            return False
        return await self.redis.expire(key, seconds)


# Global Redis client instance
redis_client = RedisClient()
