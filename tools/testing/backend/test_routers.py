#!/usr/bin/env python3
"""
Test Individual Routers
Find which router is causing the host header issue
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import get_settings

settings = get_settings()

def test_router(router_name, router_module):
    """Test individual router"""
    
    print(f"🧪 Testing router: {router_name}")
    
    # Create minimal app
    app = FastAPI(title=f"Test {router_name}")
    
    # Add CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    # Add basic route
    @app.get("/")
    async def root():
        return {"message": f"Testing {router_name}", "status": "ok"}
    
    try:
        # Import and include the router
        if router_name == "auth":
            from api import auth
            app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
        elif router_name == "analysis":
            from api import analysis
            app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["email-analysis"])
        elif router_name == "security":
            from api import security
            app.include_router(security.router, prefix="/api/v1/security", tags=["security-management"])
        elif router_name == "users":
            from api import users
            app.include_router(users.router, prefix="/api/v1/users", tags=["user-management"])
        elif router_name == "admin":
            from api import admin
            app.include_router(admin.router, prefix="/api/v1/admin", tags=["administration"])
        elif router_name == "appeals":
            from api import appeals
            app.include_router(appeals.router, prefix="/api/v1/appeals", tags=["appeals"])
        elif router_name == "audit":
            from api import audit
            app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
        elif router_name == "models":
            from api import models
            app.include_router(models.router, prefix="/api/v1/models", tags=["ai-models"])
        
        print(f"   ✅ Router {router_name} imported and included successfully")
        return app
        
    except Exception as e:
        print(f"   ❌ Router {router_name} failed: {e}")
        return None

def main():
    """Test each router individually"""
    
    print("🔍 Individual Router Testing")
    print("=" * 60)
    
    routers = [
        "auth",
        "analysis", 
        "security",
        "users",
        "admin",
        "appeals",
        "audit",
        "models"
    ]
    
    for router_name in routers:
        print(f"\n{'='*20} Testing {router_name} {'='*20}")
        
        app = test_router(router_name, router_name)
        
        if app:
            print(f"🚀 Starting test server for {router_name} on port 8010...")
            try:
                # Start server briefly to test
                uvicorn.run(app, host="0.0.0.0", port=8010, log_level="error")
            except KeyboardInterrupt:
                print(f"⏹️ Test for {router_name} interrupted")
            except Exception as e:
                print(f"❌ Server error for {router_name}: {e}")
        
        input(f"Press Enter to test next router...")

if __name__ == "__main__":
    main()
