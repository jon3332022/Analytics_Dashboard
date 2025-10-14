"""
Rate limiting middleware using Redis.
"""
import time
from typing import Callable
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.infrastructure.cache import redis_service
from app.core.logging import logger


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using sliding window algorithm."""
    
    def __init__(self, app, calls: int = 100, period: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            app: FastAPI application
            calls: Maximum number of calls allowed
            period: Time period in seconds
        """
        super().__init__(app)
        self.calls = calls
        self.period = period
    
    async def dispatch(self, request: Request, call_next: Callable):
        """Process request with rate limiting."""
        # Get client identifier (IP or user ID if authenticated)
        client_ip = request.client.host if request.client else "unknown"
        user_id = None
        
        # Try to get user ID from auth header
        auth_header = request.headers.get("Authorization")
        if auth_header:
            # Extract user ID from token (simplified)
            user_id = auth_header.split(".")[-1][:16]  # Use part of token as ID
        
        identifier = user_id if user_id else client_ip
        key = f"rate_limit:{identifier}"
        
        try:
            # Get current request count
            count = await redis_service.get(key)
            current_count = int(count) if count else 0
            
            if current_count >= self.calls:
                logger.warning(f"Rate limit exceeded for {identifier}")
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Max {self.calls} requests per {self.period} seconds.",
                    headers={"Retry-After": str(self.period)}
                )
            
            # Increment counter
            await redis_service.increment(key)
            
            # Set expiration on first request
            if current_count == 0:
                await redis_service.expire(key, self.period)
            
        except HTTPException:
            raise
        except Exception as e:
            # If Redis fails, log but don't block request
            logger.error(f"Rate limit check failed: {e}")
        
        response = await call_next(request)
        
        # Add rate limit headers
        try:
            count = await redis_service.get(key)
            remaining = self.calls - int(count) if count else self.calls
            response.headers["X-RateLimit-Limit"] = str(self.calls)
            response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))
            response.headers["X-RateLimit-Reset"] = str(int(time.time()) + self.period)
        except Exception as e:
            logger.error(f"Failed to add rate limit headers: {e}")
        
        return response


def get_rate_limit_key(identifier: str, endpoint: str = "") -> str:
    """Generate rate limit key."""
    if endpoint:
        return f"rate_limit:{identifier}:{endpoint}"
    return f"rate_limit:{identifier}"
