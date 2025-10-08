"""
Redis client configuration and utilities
Used for caching and rate limiting
"""

import logging
from typing import Optional, Any
import json
from redis import asyncio as aioredis
from redis.exceptions import RedisError

from app.core.config import settings


logger = logging.getLogger(__name__)

__all__ = ["RedisClient", "redis_client", "make_cache_key", "cached"]


class RedisClient:
    """
    Async Redis client wrapper with caching utilities
    """

    def __init__(self):
        """Initialize Redis client"""
        self.redis: Optional[aioredis.Redis] = None
        self.enabled = settings.REDIS_ENABLED

    async def connect(self) -> None:
        """
        Connect to Redis server

        Creates connection pool and tests connection
        """
        if not self.enabled:
            logger.warning("Redis is disabled in settings")
            return

        try:
            self.redis = await aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                max_connections=settings.REDIS_MAX_CONNECTIONS,
            )
            # Test connection
            await self.redis.ping()
            logger.info("✅ Connected to Redis successfully")
        except RedisError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.enabled = False
            self.redis = None

    async def disconnect(self) -> None:
        """Close Redis connection"""
        if self.redis:
            await self.redis.close()
            logger.info("Redis connection closed")

    async def get(self, key: str) -> Optional[str]:
        """
        Get value from Redis

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        if not self.enabled or not self.redis:
            return None

        try:
            value = await self.redis.get(key)
            return value
        except RedisError as e:
            logger.error(f"Redis GET error for key {key}: {e}")
            return None

    async def set(
        self,
        key: str,
        value: str,
        expire: Optional[int] = None,
    ) -> bool:
        """
        Set value in Redis

        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration time in seconds

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.redis:
            return False

        try:
            await self.redis.set(key, value, ex=expire)
            return True
        except RedisError as e:
            logger.error(f"Redis SET error for key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete key from Redis

        Args:
            key: Cache key

        Returns:
            True if deleted, False otherwise
        """
        if not self.enabled or not self.redis:
            return False

        try:
            await self.redis.delete(key)
            return True
        except RedisError as e:
            logger.error(f"Redis DELETE error for key {key}: {e}")
            return False

    async def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis

        Args:
            key: Cache key

        Returns:
            True if exists, False otherwise
        """
        if not self.enabled or not self.redis:
            return False

        try:
            result = await self.redis.exists(key)
            return bool(result)
        except RedisError as e:
            logger.error(f"Redis EXISTS error for key {key}: {e}")
            return False

    async def increment(
        self, key: str, amount: int = 1, expire: Optional[int] = None
    ) -> Optional[int]:
        """
        Increment value in Redis (for rate limiting)

        Args:
            key: Cache key
            amount: Amount to increment
            expire: Set expiration if key doesn't exist

        Returns:
            New value or None on error
        """
        if not self.enabled or not self.redis:
            return None

        try:
            pipeline = self.redis.pipeline()
            pipeline.incrby(key, amount)
            if expire:
                pipeline.expire(key, expire)
            results = await pipeline.execute()
            return results[0]
        except RedisError as e:
            logger.error(f"Redis INCREMENT error for key {key}: {e}")
            return None

    async def get_json(self, key: str) -> Optional[Any]:
        """
        Get JSON value from Redis

        Args:
            key: Cache key

        Returns:
            Deserialized JSON or None
        """
        value = await self.get(key)
        if value is None:
            return None

        try:
            return json.loads(value)
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for key {key}: {e}")
            return None

    async def set_json(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
    ) -> bool:
        """
        Set JSON value in Redis

        Args:
            key: Cache key
            value: Value to serialize and cache
            expire: Expiration time in seconds

        Returns:
            True if successful, False otherwise
        """
        try:
            json_value = json.dumps(value)
            return await self.set(key, json_value, expire)
        except (TypeError, json.JSONEncodeError) as e:
            logger.error(f"JSON encode error for key {key}: {e}")
            return False

    async def flush_all(self) -> bool:
        """
        Flush all Redis data (use with caution!)

        Returns:
            True if successful, False otherwise
        """
        if not self.enabled or not self.redis:
            return False

        try:
            await self.redis.flushall()
            logger.warning("Redis FLUSHALL executed - all data deleted")
            return True
        except RedisError as e:
            logger.error(f"Redis FLUSHALL error: {e}")
            return False

    async def get_keys_pattern(self, pattern: str) -> list[str]:
        """
        Get all keys matching pattern

        Args:
            pattern: Key pattern (e.g., "cache:*")

        Returns:
            List of matching keys
        """
        if not self.enabled or not self.redis:
            return []

        try:
            keys = await self.redis.keys(pattern)
            return keys
        except RedisError as e:
            logger.error(f"Redis KEYS error for pattern {pattern}: {e}")
            return []

    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern

        Args:
            pattern: Key pattern (e.g., "cache:user:*")

        Returns:
            Number of keys deleted
        """
        if not self.enabled or not self.redis:
            return 0

        try:
            keys = await self.get_keys_pattern(pattern)
            if keys:
                await self.redis.delete(*keys)
                return len(keys)
            return 0
        except RedisError as e:
            logger.error(f"Redis DELETE PATTERN error for {pattern}: {e}")
            return 0


# Global Redis client instance
redis_client = RedisClient()


# Helper functions for common cache operations
def make_cache_key(*parts: str) -> str:
    """
    Create a cache key from parts

    Args:
        *parts: Key components

    Returns:
        Cache key string

    Example:
        make_cache_key("user", "123", "profile") -> "user:123:profile"
    """
    return ":".join(str(part) for part in parts)


async def cached(
    key: str,
    fetch_func,
    expire: int = 300,
) -> Optional[Any]:
    """
    Cache decorator-like function

    Args:
        key: Cache key
        fetch_func: Async function to fetch data if not cached
        expire: Cache expiration in seconds

    Returns:
        Cached or fresh data
    """
    # Try to get from cache
    cached_value = await redis_client.get_json(key)
    if cached_value is not None:
        return cached_value

    # Fetch fresh data
    fresh_data = await fetch_func()

    # Cache it
    await redis_client.set_json(key, fresh_data, expire)

    return fresh_data
