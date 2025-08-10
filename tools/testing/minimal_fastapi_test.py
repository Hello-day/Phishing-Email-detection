#!/usr/bin/env python3
"""
Minimal FastAPI Test
Create a minimal FastAPI app to isolate the host header issue
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
import threading
import time

def create_minimal_app():
    """Create minimal FastAPI app without any custom middleware"""
    
    app = FastAPI(title="Minimal Test App")
    
    # Add only CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {"message": "Minimal FastAPI app working"}
    
    @app.get("/test")
    async def test():
        return {"status": "ok", "app": "minimal"}
    
    return app

def test_minimal_app():
    """Test the minimal app to see if host header issue persists"""
    
    print("🧪 Testing Minimal FastAPI App")
    print("-" * 50)
    
    # Create minimal app
    app = create_minimal_app()
    
    # Start server in background thread
    def run_server():
        uvicorn.run(app, host="0.0.0.0", port=8001, log_level="error")
    
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    print("⏳ Starting minimal server on port 8001...")
    time.sleep(3)
    
    # Test different host headers
    test_cases = [
        {
            "url": "http://localhost:8001/",
            "headers": {"Host": "localhost:8001"},
            "description": "localhost with correct port"
        },
        {
            "url": "http://127.0.0.1:8001/",
            "headers": {"Host": "127.0.0.1:8001"},
            "description": "IP with correct port"
        },
        {
            "url": "http://localhost:8001/",
            "headers": {"Host": "localhost:3005"},
            "description": "localhost with different port (proxy scenario)"
        },
        {
            "url": "http://localhost:8001/",
            "headers": {},
            "description": "No host header"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🔍 Testing: {test_case['description']}")
        try:
            response = requests.get(
                test_case["url"],
                headers=test_case["headers"],
                timeout=5
            )
            
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                print(f"   ✅ Success: {response.json()}")
            else:
                print(f"   ❌ Error: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
    
    print(f"\n📊 Minimal App Test Complete")
    return True

def compare_with_main_app():
    """Compare results with main application"""
    
    print(f"\n🔄 Comparing with Main Application")
    print("-" * 50)
    
    # Test main app on port 8000
    test_cases = [
        {
            "url": "http://localhost:8000/",
            "description": "Main app root"
        },
        {
            "url": "http://localhost:8000/api/v1/",
            "description": "Main app API"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🔍 Testing: {test_case['description']}")
        try:
            response = requests.get(test_case["url"], timeout=5)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                print(f"   ✅ Success")
            else:
                print(f"   ❌ Error: {response.text}")
        except Exception as e:
            print(f"   ❌ Request failed: {e}")

def main():
    """Main test execution"""
    
    print("🔬 Minimal FastAPI Host Header Analysis")
    print("=" * 60)
    print("Testing with minimal app to isolate the issue")
    print("=" * 60)
    
    try:
        # Test minimal app
        test_minimal_app()
        
        # Compare with main app
        compare_with_main_app()
        
        print(f"\n" + "=" * 60)
        print(f"📋 ANALYSIS RESULTS")
        print(f"=" * 60)
        print(f"If minimal app works but main app doesn't:")
        print(f"   → Issue is in main app configuration/middleware")
        print(f"If both apps fail:")
        print(f"   → Issue is in uvicorn/environment configuration")
        print(f"If both apps work:")
        print(f"   → Issue might be in request format or proxy configuration")
        
    except KeyboardInterrupt:
        print(f"\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test error: {e}")

if __name__ == "__main__":
    main()
