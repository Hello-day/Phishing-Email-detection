#!/usr/bin/env python3
"""
Check Current App Middleware Stack
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_app_middleware():
    """Check the middleware stack of the current app"""
    
    print("🔍 Checking Current App Middleware Stack")
    print("=" * 50)
    
    try:
        # Import the current app
        from main import app
        
        print(f"App title: {app.title}")
        print(f"App version: {app.version}")
        print(f"Total middleware: {len(app.user_middleware)}")
        
        print(f"\nMiddleware Stack:")
        for i, middleware in enumerate(app.user_middleware):
            middleware_class = middleware.cls.__name__
            print(f"   {i+1}. {middleware_class}")
            
            # Check for TrustedHostMiddleware
            if 'TrustedHost' in middleware_class:
                print(f"      🚨 FOUND TRUSTEDHOSTMIDDLEWARE!")
                print(f"      Args: {middleware.args}")
                print(f"      Kwargs: {middleware.kwargs}")
                
                # Try to get allowed_hosts
                if hasattr(middleware, 'kwargs') and 'allowed_hosts' in middleware.kwargs:
                    allowed_hosts = middleware.kwargs['allowed_hosts']
                    print(f"      Allowed hosts: {allowed_hosts}")
        
        # Check routes
        print(f"\nRoutes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                methods = getattr(route, 'methods', ['N/A'])
                print(f"   {methods} {route.path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking app: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    check_app_middleware()
