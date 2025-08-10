#!/usr/bin/env python3
"""
Test Different Uvicorn Configurations
Try to isolate the uvicorn-level host validation
"""

import uvicorn
from fastapi import FastAPI
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_simple_app():
    """Create the simplest possible FastAPI app"""
    app = FastAPI(title="Simple Test")
    
    @app.get("/")
    async def root():
        return {"message": "Simple app working"}
    
    return app

def test_uvicorn_config_1():
    """Test 1: Standard uvicorn configuration"""
    print("🧪 Test 1: Standard uvicorn configuration")
    
    app = create_simple_app()
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8020,
            log_level="debug"
        )
    except KeyboardInterrupt:
        print("Test 1 interrupted")

def test_uvicorn_config_2():
    """Test 2: Uvicorn with different host binding"""
    print("🧪 Test 2: Uvicorn with localhost binding")
    
    app = create_simple_app()
    
    try:
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8021,
            log_level="debug"
        )
    except KeyboardInterrupt:
        print("Test 2 interrupted")

def test_uvicorn_config_3():
    """Test 3: Uvicorn with proxy headers enabled"""
    print("🧪 Test 3: Uvicorn with proxy headers")
    
    app = create_simple_app()
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8022,
            log_level="debug",
            proxy_headers=True,
            forwarded_allow_ips="*"
        )
    except KeyboardInterrupt:
        print("Test 3 interrupted")

def test_uvicorn_config_4():
    """Test 4: Uvicorn with server header disabled"""
    print("🧪 Test 4: Uvicorn with server header disabled")
    
    app = create_simple_app()
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8023,
            log_level="debug",
            server_header=False,
            date_header=False
        )
    except KeyboardInterrupt:
        print("Test 4 interrupted")

def test_uvicorn_config_5():
    """Test 5: Uvicorn with all validation disabled"""
    print("🧪 Test 5: Uvicorn with all validation disabled")
    
    app = create_simple_app()
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8024,
            log_level="debug",
            server_header=False,
            date_header=False,
            proxy_headers=True,
            forwarded_allow_ips="*",
            access_log=False
        )
    except KeyboardInterrupt:
        print("Test 5 interrupted")

def main():
    """Run uvicorn configuration tests"""
    
    print("🔍 Uvicorn Configuration Testing")
    print("=" * 50)
    print("Testing different uvicorn configurations to isolate host validation")
    print("=" * 50)
    
    tests = [
        test_uvicorn_config_1,
        test_uvicorn_config_2,
        test_uvicorn_config_3,
        test_uvicorn_config_4,
        test_uvicorn_config_5,
    ]
    
    for test_func in tests:
        print(f"\n{'='*30}")
        try:
            test_func()
        except KeyboardInterrupt:
            print(f"⏹️ Test interrupted - moving to next")
            continue
        except Exception as e:
            print(f"❌ Test error: {e}")
            continue
        
        input("Press Enter to continue to next test...")

if __name__ == "__main__":
    main()
