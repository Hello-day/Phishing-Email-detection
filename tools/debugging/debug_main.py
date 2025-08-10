"""
Debug Main Application
Incrementally add components to isolate the host header issue
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("🔍 Debug: Starting incremental component testing...")

# Step 1: Test with just basic imports
print("✅ Step 1: Basic imports successful")

# Step 2: Test with config
try:
    from core.config import get_settings
    settings = get_settings()
    print("✅ Step 2: Config import successful")
except Exception as e:
    print(f"❌ Step 2: Config import failed: {e}")
    sys.exit(1)

# Step 3: Test with logging
try:
    from core.logging import setup_logging
    setup_logging()
    logger = logging.getLogger(__name__)
    print("✅ Step 3: Logging setup successful")
except Exception as e:
    print(f"❌ Step 3: Logging setup failed: {e}")
    sys.exit(1)

# Step 4: Test with database
try:
    from core.database import init_db, close_db
    print("✅ Step 4: Database import successful")
except Exception as e:
    print(f"❌ Step 4: Database import failed: {e}")
    sys.exit(1)

# Step 5: Create lifespan manager
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager"""
    try:
        logger.info("🚀 Starting Intelligent Security Policy Center")
        await init_db()
        logger.info("✅ Database initialized successfully")
        yield
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")
        raise
    finally:
        await close_db()
        logger.info("🔄 Application shutdown complete")

print("✅ Step 5: Lifespan manager created")

# Step 6: Create FastAPI app with lifespan
try:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Intelligent Security Policy Center API",
        lifespan=lifespan
    )
    print("✅ Step 6: FastAPI app created with lifespan")
except Exception as e:
    print(f"❌ Step 6: FastAPI app creation failed: {e}")
    sys.exit(1)

# Step 7: Add CORS middleware
try:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins for development
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    print("✅ Step 7: CORS middleware added")
except Exception as e:
    print(f"❌ Step 7: CORS middleware failed: {e}")
    sys.exit(1)

# Step 8: Add basic routes
@app.get("/")
async def root():
    return {"message": "Debug app working", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy", "app": "debug"}

print("✅ Step 8: Basic routes added")

# Step 9: Test with API router import (but don't include it yet)
try:
    from api import api_router
    print("✅ Step 9: API router import successful")
    
    # Step 10: Include API router
    app.include_router(api_router)
    print("✅ Step 10: API router included")
    
except Exception as e:
    print(f"❌ Step 9/10: API router failed: {e}")
    print("🔍 This might be where the problem is!")
    # Continue without API router for testing
    
    @app.get("/api/v1/")
    async def api_root():
        return {"message": "API working without router", "version": "1.0"}

print("🎯 Debug app setup complete!")
print("🚀 Starting server on port 8003...")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
