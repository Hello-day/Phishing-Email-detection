#!/usr/bin/env python3
"""
Host Header Issue Diagnostic Tool
Deep analysis of the "Invalid host header" problem
"""

import requests
import socket
import sys
import json
from urllib.parse import urlparse

def test_raw_http_request():
    """Test raw HTTP request to understand the exact error source"""
    
    print("🔍 Raw HTTP Request Analysis")
    print("-" * 50)
    
    # Test different host headers
    test_cases = [
        {
            "host": "localhost:8000",
            "description": "Standard localhost"
        },
        {
            "host": "127.0.0.1:8000", 
            "description": "IP address"
        },
        {
            "host": "0.0.0.0:8000",
            "description": "Wildcard bind address"
        },
        {
            "host": "localhost:3005",
            "description": "Frontend proxy host"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 Testing Host: {test_case['host']} ({test_case['description']})")
        
        try:
            # Create raw HTTP request
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect(('127.0.0.1', 8000))
            
            # Send HTTP request with specific host header
            request = f"""GET /api/v1/ HTTP/1.1\r
Host: {test_case['host']}\r
Connection: close\r
User-Agent: DiagnosticTool/1.0\r
Accept: application/json\r
\r
"""
            
            sock.send(request.encode())
            response = sock.recv(4096).decode()
            sock.close()
            
            # Parse response
            lines = response.split('\n')
            status_line = lines[0] if lines else "No response"
            
            print(f"   Status: {status_line.strip()}")
            
            # Look for specific error messages
            if "Invalid host header" in response:
                print(f"   ❌ Invalid host header error detected")
                # Find the exact error location
                for line in lines:
                    if "Invalid host header" in line:
                        print(f"   Error detail: {line.strip()}")
            elif "200 OK" in status_line:
                print(f"   ✅ Request successful")
            elif "400" in status_line:
                print(f"   ⚠️ Bad request - checking body...")
                body_start = False
                for line in lines:
                    if body_start or line.strip() == "":
                        body_start = True
                        if line.strip():
                            print(f"   Body: {line.strip()}")
            else:
                print(f"   ⚠️ Unexpected response")
                
        except Exception as e:
            print(f"   ❌ Connection error: {e}")

def analyze_uvicorn_config():
    """Analyze uvicorn configuration and potential issues"""
    
    print(f"\n🔧 Uvicorn Configuration Analysis")
    print("-" * 50)
    
    try:
        import uvicorn
        from uvicorn.config import Config
        
        print(f"Uvicorn version: {uvicorn.__version__}")
        
        # Check default configuration
        config = Config("main:app", host="0.0.0.0", port=8000)
        print(f"Default host: {config.host}")
        print(f"Default port: {config.port}")
        print(f"Trusted hosts: {getattr(config, 'trusted_hosts', 'Not set')}")
        
        # Check for any host validation settings
        config_dict = vars(config)
        host_related_settings = {k: v for k, v in config_dict.items() if 'host' in k.lower()}
        
        if host_related_settings:
            print(f"Host-related settings:")
            for key, value in host_related_settings.items():
                print(f"   {key}: {value}")
        else:
            print(f"No explicit host-related settings found")
            
    except Exception as e:
        print(f"❌ Error analyzing uvicorn config: {e}")

def check_fastapi_app_config():
    """Check FastAPI application configuration"""
    
    print(f"\n⚡ FastAPI Application Analysis")
    print("-" * 50)
    
    try:
        # Add backend to path
        sys.path.insert(0, 'backend')
        
        # Import the app
        from main import app
        
        print(f"FastAPI app created successfully")
        print(f"App title: {app.title}")
        print(f"App version: {app.version}")
        
        # Check middleware
        print(f"\nMiddleware stack:")
        for i, middleware in enumerate(app.user_middleware):
            middleware_class = middleware.cls.__name__
            print(f"   {i+1}. {middleware_class}")
            
            # Check for host-related middleware
            if 'host' in middleware_class.lower() or 'trusted' in middleware_class.lower():
                print(f"      ⚠️ Potential host validation middleware detected")
        
        # Check routes
        print(f"\nRegistered routes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                print(f"   {route.methods if hasattr(route, 'methods') else 'N/A'} {route.path}")
        
    except Exception as e:
        print(f"❌ Error analyzing FastAPI app: {e}")

def check_starlette_host_validation():
    """Check if Starlette has built-in host validation"""
    
    print(f"\n🌟 Starlette Host Validation Check")
    print("-" * 50)
    
    try:
        import starlette
        from starlette.applications import Starlette
        from starlette.middleware.trustedhost import TrustedHostMiddleware
        
        print(f"Starlette version: {starlette.__version__}")
        
        # Check TrustedHostMiddleware source or behavior
        print(f"TrustedHostMiddleware available: {TrustedHostMiddleware is not None}")
        
        # Check if there's any default host validation
        test_app = Starlette()
        print(f"Default Starlette app middleware: {len(test_app.user_middleware)}")
        
    except Exception as e:
        print(f"❌ Error checking Starlette: {e}")

def check_h11_http_parsing():
    """Check H11 HTTP parsing for host validation"""
    
    print(f"\n🌐 H11 HTTP Parser Analysis")
    print("-" * 50)
    
    try:
        import h11
        
        print(f"H11 version: {h11.__version__}")
        
        # Test H11 parsing with different host headers
        test_requests = [
            b"GET / HTTP/1.1\r\nHost: localhost:8000\r\n\r\n",
            b"GET / HTTP/1.1\r\nHost: 127.0.0.1:8000\r\n\r\n", 
            b"GET / HTTP/1.1\r\nHost: 0.0.0.0:8000\r\n\r\n",
        ]
        
        for i, request_bytes in enumerate(test_requests):
            try:
                conn = h11.Connection(h11.CLIENT)
                events = []
                conn.receive_data(request_bytes)
                
                while True:
                    event = conn.next_event()
                    if event is h11.NEED_DATA:
                        break
                    events.append(event)
                    if isinstance(event, h11.EndOfMessage):
                        break
                
                print(f"   Request {i+1}: Parsed successfully")
                for event in events:
                    if isinstance(event, h11.Request):
                        headers = dict(event.headers)
                        host = headers.get(b'host', b'').decode()
                        print(f"      Host header: {host}")
                        
            except Exception as e:
                print(f"   Request {i+1}: Parse error - {e}")
                
    except Exception as e:
        print(f"❌ Error checking H11: {e}")

def main():
    """Main diagnostic execution"""
    
    print("🔍 Host Header Issue - Root Cause Analysis")
    print("=" * 70)
    print("Systematic investigation of 'Invalid host header' problem")
    print("=" * 70)
    
    # Run all diagnostic tests
    test_raw_http_request()
    analyze_uvicorn_config()
    check_fastapi_app_config()
    check_starlette_host_validation()
    check_h11_http_parsing()
    
    print(f"\n" + "=" * 70)
    print(f"📊 DIAGNOSTIC SUMMARY")
    print(f"=" * 70)
    print(f"🎯 Next steps based on findings:")
    print(f"   1. Check if error comes from uvicorn, starlette, or application layer")
    print(f"   2. Identify exact source of host validation")
    print(f"   3. Apply targeted fix at the correct layer")
    print(f"   4. Avoid workarounds that may cause production issues")

if __name__ == "__main__":
    main()
