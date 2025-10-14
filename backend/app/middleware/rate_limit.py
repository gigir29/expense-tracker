"""
Rate limiting middleware using Redis
"""

import logging
from typing import Callable

from fastapi import HTTPException, Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.redis import redis_client
from app.core.security import get_rate_limit_key

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware using Redis

    Limits the number of requests per client per time period
    Uses sliding window algorithm
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request with rate limiting

        Args:
            request: FastAPI request
            call_next: Next middleware/endpoint

        Returns:
            Response or raises HTTPException if rate limited
        """
        # Skip rate limiting if disabled
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        # Skip rate limiting for health checks and docs
        if request.url.path in [
            "/",
            "/health",
            "/api/health",
            "/docs",
            "/redoc",
            "/openapi.json",
        ]:
            return await call_next(request)

        # Get client identifier (IP or user ID)
        client_id = await self._get_client_identifier(request)

        # Build rate limit key
        endpoint = request.url.path
        rate_key = get_rate_limit_key(client_id, endpoint)

        # Check rate limit
        is_allowed, remaining, reset_time = await self._check_rate_limit(rate_key)

        if not is_allowed:
            # Rate limit exceeded
            logger.warning(f"Rate limit exceeded for {client_id} on {endpoint}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
                headers={
                    "X-RateLimit-Limit": str(settings.RATE_LIMIT_REQUESTS),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(reset_time),
                    "Retry-After": str(reset_time),
                },
            )

        # Process request
        response = await call_next(request)

        # Add rate limit headers to response
        response.headers["X-RateLimit-Limit"] = str(settings.RATE_LIMIT_REQUESTS)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset_time)

        return response

    async def _get_client_identifier(self, request: Request) -> str:
        """
        Get client identifier for rate limiting

        Uses user ID if authenticated, otherwise IP address

        Args:
            request: FastAPI request

        Returns:
            Client identifier string
        """
        # Try to get user from JWT token
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            # Import here to avoid circular dependency
            from app.core.security import verify_token

            user_id = verify_token(token, token_type="access")
            if user_id:
                return f"user:{user_id}"

        # Fall back to IP address
        # Check for X-Forwarded-For (proxy/load balancer)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Get first IP in the chain
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"

        return f"ip:{client_ip}"

    async def _check_rate_limit(self, rate_key: str) -> tuple[bool, int, int]:
        """
        Check if request is within rate limit

        Args:
            rate_key: Redis key for rate limiting

        Returns:
            Tuple of (is_allowed, remaining_requests, reset_time)
        """
        # If Redis is not available, allow all requests
        if not redis_client.enabled or not redis_client.redis:
            return True, settings.RATE_LIMIT_REQUESTS, 0

        try:
            # Increment counter
            current_count = await redis_client.increment(
                rate_key, amount=1, expire=settings.RATE_LIMIT_PERIOD
            )

            if current_count is None:
                # Redis error, allow request
                return True, settings.RATE_LIMIT_REQUESTS, 0

            # Check if within limit
            is_allowed = current_count <= settings.RATE_LIMIT_REQUESTS
            remaining = max(0, settings.RATE_LIMIT_REQUESTS - current_count)

            # Calculate reset time (TTL of the key)
            reset_time = settings.RATE_LIMIT_PERIOD

            return is_allowed, remaining, reset_time

        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            # On error, allow the request
            return True, settings.RATE_LIMIT_REQUESTS, 0


# Helper function to apply rate limiting to specific endpoints
async def check_endpoint_rate_limit(
    request: Request, endpoint: str, limit: int = None, period: int = None
) -> None:
    """
    Manual rate limit check for specific endpoints

    Args:
        request: FastAPI request
        endpoint: Endpoint identifier
        limit: Custom request limit (default: from settings)
        period: Custom time period in seconds (default: from settings)

    Raises:
        HTTPException: If rate limit exceeded
    """
    if not settings.RATE_LIMIT_ENABLED:
        return

    limit = limit or settings.RATE_LIMIT_REQUESTS
    period = period or settings.RATE_LIMIT_PERIOD

    # Get client identifier
    middleware = RateLimitMiddleware(None)
    client_id = await middleware._get_client_identifier(request)

    # Build rate limit key
    rate_key = get_rate_limit_key(client_id, endpoint)

    # Check rate limit
    if not redis_client.enabled or not redis_client.redis:
        return

    try:
        current_count = await redis_client.increment(rate_key, amount=1, expire=period)

        if current_count and current_count > limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded for {endpoint}. "
                f"Try again in {period} seconds.",
                headers={
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "Retry-After": str(period),
                },
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Rate limit check error for {endpoint}: {e}")
        # On error, allow the request
        return
