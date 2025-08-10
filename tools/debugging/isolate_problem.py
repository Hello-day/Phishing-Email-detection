#!/usr/bin/env python3
"""
Isolate the TrustedHostMiddleware Problem
Binary search approach to find which component adds TrustedHostMiddleware
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_app():
    """Test 1: Absolutely minimal FastAPI app"""
    print("🧪 Test 1: Minimal FastAPI app")
    
    app = FastAPI(title="Test 1 - Minimal")
    
    @app.get("/")
    async def root():
        return {"message": "Test 1 working"}
    
    return app

def test_with_cors():
    """Test 2: Add CORS middleware"""
    print("🧪 Test 2: With CORS middleware")
    
    app = FastAPI(title="Test 2 - CORS")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "Test 2 working"}
    
    return app

def test_with_config():
    """Test 3: Add config import"""
    print("🧪 Test 3: With config import")
    
    from core.config import get_settings
    settings = get_settings()
    
    app = FastAPI(title="Test 3 - Config")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "Test 3 working", "app_name": settings.APP_NAME}
    
    return app

def test_with_lifespan():
    """Test 4: Add lifespan manager"""
    print("🧪 Test 4: With lifespan manager")
    
    from contextlib import asynccontextmanager
    from core.config import get_settings
    
    settings = get_settings()
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        print("Lifespan startup")
        yield
        print("Lifespan shutdown")
    
    app = FastAPI(title="Test 4 - Lifespan", lifespan=lifespan)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "Test 4 working"}
    
    return app

def test_with_database():
    """Test 5: Add database imports"""
    print("🧪 Test 5: With database imports")
    
    from contextlib import asynccontextmanager
    from core.config import get_settings
    from core.database import init_db, close_db
    
    settings = get_settings()
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        print("Initializing database...")
        await init_db()
        yield
        await close_db()
    
    app = FastAPI(title="Test 5 - Database", lifespan=lifespan)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "Test 5 working"}
    
    return app

def test_with_api_router():
    """Test 6: Add API router"""
    print("🧪 Test 6: With API router")
    
    from contextlib import asynccontextmanager
    from core.config import get_settings
    from core.database import init_db, close_db
    from api import api_router
    
    settings = get_settings()
    
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        print("Initializing database...")
        await init_db()
        yield
        await close_db()
    
    app = FastAPI(title="Test 6 - API Router", lifespan=lifespan)
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    # This is where the problem might be!
    app.include_router(api_router)
    
    @app.get("/")
    async def root():
        return {"message": "Test 6 working"}
    
    return app

def run_test(test_func, port):
    """Run a specific test"""
    
    try:
        app = test_func()
        print(f"✅ App created successfully")
        
        # Check middleware stack
        print(f"Middleware count: {len(app.user_middleware)}")
        for i, middleware in enumerate(app.user_middleware):
            middleware_name = middleware.cls.__name__
            print(f"   {i+1}. {middleware_name}")
            
            # Check if TrustedHostMiddleware was added
            if 'TrustedHost' in middleware_name:
                print(f"   🚨 FOUND TRUSTEDHOSTMIDDLEWARE!")
                return False
        
        print(f"🚀 Starting server on port {port}...")
        uvicorn.run(app, host="0.0.0.0", port=port, log_level="error")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    return True

def main():
    """Run all tests to isolate the problem"""
    
    print("🔍 Binary Search for TrustedHostMiddleware Problem")
    print("=" * 70)
    
    tests = [
        (test_basic_app, 8010),
        (test_with_cors, 8011),
        (test_with_config, 8012),
        (test_with_lifespan, 8013),
        (test_with_database, 8014),
        (test_with_api_router, 8015),
    ]
    
    for test_func, port in tests:
        print(f"\n{'='*50}")
        try:
            run_test(test_func, port)
        except KeyboardInterrupt:
            print(f"⏹️ Test interrupted - moving to next")
            continue
        except Exception as e:
            print(f"❌ Test error: {e}")
            continue
        
        input("Press Enter to continue to next test...")

if __name__ == "__main__":
    main()
