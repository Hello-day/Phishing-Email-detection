"""
Rate Limiting Middleware
Implements intelligent rate limiting for API endpoints
"""

import time
import asyncio
from typing import Dict, Optional, Callable, Any
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Advanced rate limiter with multiple strategies
    """
    
    def __init__(self):
        # Store request timestamps for each client
        self.request_history: Dict[str, deque] = defaultdict(lambda: deque())
        # Store blocked clients with unblock time
        self.blocked_clients: Dict[str, float] = {}
        # Lock for thread safety
        self._lock = asyncio.Lock()
    
    async def is_allowed(
        self, 
        client_id: str, 
        max_requests: int = 100, 
        window_seconds: int = 3600,
        burst_max: int = 10,
        burst_window: int = 60
    ) -> tuple[bool, Optional[Dict[str, Any]]]:
        """
        Check if request is allowed based on rate limiting rules
        
        Args:
            client_id: Unique identifier for the client
            max_requests: Maximum requests per window
            window_seconds: Time window in seconds
            burst_max: Maximum burst requests
            burst_window: Burst window in seconds
            
        Returns:
            (is_allowed, rate_limit_info)
        """
        async with self._lock:
            current_time = time.time()
            
            # Check if client is currently blocked
            if client_id in self.blocked_clients:
                if current_time < self.blocked_clients[client_id]:
                    remaining_time = int(self.blocked_clients[client_id] - current_time)
                    return False, {
                        'blocked': True,
                        'remaining_time': remaining_time,
                        'reason': 'Rate limit exceeded'
                    }
                else:
                    # Unblock client
                    del self.blocked_clients[client_id]
            
            # Get request history for this client
            history = self.request_history[client_id]
            
            # Clean old requests outside the window
            cutoff_time = current_time - window_seconds
            while history and history[0] < cutoff_time:
                history.popleft()
            
            # Check burst rate (short-term)
            burst_cutoff = current_time - burst_window
            burst_requests = sum(1 for timestamp in history if timestamp > burst_cutoff)
            
            if burst_requests >= burst_max:
                # Block client for burst window
                self.blocked_clients[client_id] = current_time + burst_window
                logger.warning(f"Client {client_id} blocked for burst rate limit")
                return False, {
                    'blocked': True,
                    'remaining_time': burst_window,
                    'reason': 'Burst rate limit exceeded'
                }
            
            # Check overall rate limit
            if len(history) >= max_requests:
                # Block client for remaining window time
                oldest_request = history[0]
                remaining_time = int(window_seconds - (current_time - oldest_request))
                self.blocked_clients[client_id] = current_time + remaining_time
                logger.warning(f"Client {client_id} blocked for rate limit")
                return False, {
                    'blocked': True,
                    'remaining_time': remaining_time,
                    'reason': 'Rate limit exceeded'
                }
            
            # Request is allowed, record it
            history.append(current_time)
            
            # Calculate rate limit info
            remaining_requests = max_requests - len(history)
            reset_time = int(history[0] + window_seconds) if history else int(current_time + window_seconds)
            
            return True, {
                'blocked': False,
                'remaining_requests': remaining_requests,
                'reset_time': reset_time,
                'window_seconds': window_seconds
            }
    
    async def cleanup_old_data(self, max_age_hours: int = 24):
        """Clean up old data to prevent memory leaks"""
        async with self._lock:
            current_time = time.time()
            cutoff_time = current_time - (max_age_hours * 3600)
            
            # Clean request history
            clients_to_remove = []
            for client_id, history in self.request_history.items():
                # Remove old requests
                while history and history[0] < cutoff_time:
                    history.popleft()
                
                # Remove clients with no recent requests
                if not history:
                    clients_to_remove.append(client_id)
            
            for client_id in clients_to_remove:
                del self.request_history[client_id]
            
            # Clean blocked clients
            blocked_to_remove = [
                client_id for client_id, unblock_time in self.blocked_clients.items()
                if current_time > unblock_time
            ]
            
            for client_id in blocked_to_remove:
                del self.blocked_clients[client_id]


# Global rate limiter instance
rate_limiter = RateLimiter()


def get_client_id(request: Request) -> str:
    """
    Extract client identifier from request
    """
    # Try to get user ID from authentication
    if hasattr(request.state, 'user') and request.state.user:
        return f"user:{request.state.user.id}"
    
    # Fall back to IP address
    client_ip = request.client.host if request.client else "unknown"
    
    # Check for forwarded IP (behind proxy)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
    
    return f"ip:{client_ip}"


async def rate_limit_middleware(request: Request, call_next: Callable) -> JSONResponse:
    """
    Rate limiting middleware for FastAPI
    """
    # Skip rate limiting for certain paths
    skip_paths = ["/health", "/docs", "/openapi.json", "/favicon.ico"]
    if any(request.url.path.startswith(path) for path in skip_paths):
        return await call_next(request)
    
    client_id = get_client_id(request)
    
    # Different rate limits for different endpoint types
    if request.url.path.startswith("/api/v1/auth"):
        # Stricter limits for authentication endpoints
        max_requests, window_seconds = 20, 3600  # 20 per hour
        burst_max, burst_window = 5, 300  # 5 per 5 minutes
    elif request.url.path.startswith("/api/v1/analysis"):
        # Moderate limits for analysis endpoints
        max_requests, window_seconds = 50, 3600  # 50 per hour
        burst_max, burst_window = 10, 60  # 10 per minute
    else:
        # Default limits for other endpoints
        max_requests, window_seconds = 100, 3600  # 100 per hour
        burst_max, burst_window = 20, 60  # 20 per minute
    
    # Check rate limit
    is_allowed, rate_info = await rate_limiter.is_allowed(
        client_id, max_requests, window_seconds, burst_max, burst_window
    )
    
    if not is_allowed:
        logger.warning(f"Rate limit exceeded for {client_id}: {rate_info}")
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": "Rate limit exceeded",
                "message": rate_info.get('reason', 'Too many requests'),
                "retry_after": rate_info.get('remaining_time', 60)
            },
            headers={
                "Retry-After": str(rate_info.get('remaining_time', 60))
            }
        )
    
    # Add rate limit headers to response
    response = await call_next(request)
    
    if hasattr(response, 'headers') and rate_info:
        response.headers["X-RateLimit-Limit"] = str(max_requests)
        response.headers["X-RateLimit-Remaining"] = str(rate_info.get('remaining_requests', 0))
        response.headers["X-RateLimit-Reset"] = str(rate_info.get('reset_time', 0))
    
    return response


# Background task to clean up old data
async def cleanup_rate_limiter():
    """Background task to clean up old rate limiter data"""
    while True:
        try:
            await rate_limiter.cleanup_old_data()
            await asyncio.sleep(3600)  # Run every hour
        except Exception as e:
            logger.error(f"Error in rate limiter cleanup: {e}")
            await asyncio.sleep(300)  # Retry in 5 minutes
