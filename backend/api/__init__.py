"""
FastAPI routes package
"""

from fastapi import APIRouter

# Import all routers
from . import auth, analysis, security, admin, users, appeals, audit, models

# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["email-analysis"])
api_router.include_router(security.router, prefix="/security", tags=["security-management"])
api_router.include_router(users.router, prefix="/users", tags=["user-management"])
api_router.include_router(admin.router, prefix="/admin", tags=["administration"])
api_router.include_router(appeals.router, tags=["appeals"])
api_router.include_router(audit.router, tags=["audit"])
api_router.include_router(models.router, tags=["ai-models"])

__all__ = ["api_router"] 