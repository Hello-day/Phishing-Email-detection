#!/usr/bin/env python3
"""
Debug Middleware Injection
Find where TrustedHostMiddleware is being added
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def trace_middleware_additions():
    """Trace when middleware is added to the app"""
    
    print("🔍 Tracing Middleware Additions")
    print("=" * 50)
    
    # Monkey patch FastAPI to trace middleware additions
    from fastapi import FastAPI
    original_add_middleware = FastAPI.add_middleware
    
    def traced_add_middleware(self, middleware_class, **kwargs):
        print(f"🚨 MIDDLEWARE ADDED: {middleware_class.__name__}")
        print(f"   Args: {kwargs}")
        
        # Print stack trace to see where it's being added from
        import traceback
        print(f"   Stack trace:")
        for line in traceback.format_stack()[:-1]:
            if 'site-packages' not in line and 'python' not in line.lower():
                print(f"      {line.strip()}")
        
        return original_add_middleware(self, middleware_class, **kwargs)
    
    FastAPI.add_middleware = traced_add_middleware
    
    print("✅ Middleware tracing enabled")
    
    # Now import and create the app
    print("\n📦 Importing main app...")
    
    try:
        from main import app
        print(f"✅ App imported successfully")
        print(f"Final middleware count: {len(app.user_middleware)}")
        
        for i, middleware in enumerate(app.user_middleware):
            middleware_class = middleware.cls.__name__
            print(f"   {i+1}. {middleware_class}")
            
            if 'TrustedHost' in middleware_class:
                print(f"      🚨 FOUND TRUSTEDHOSTMIDDLEWARE!")
                print(f"      Args: {middleware.args}")
                print(f"      Kwargs: {middleware.kwargs}")
        
    except Exception as e:
        print(f"❌ Error importing app: {e}")
        import traceback
        traceback.print_exc()

def check_environment_variables():
    """Check if any environment variables might be causing this"""
    
    print(f"\n🌍 Checking Environment Variables")
    print("=" * 50)
    
    relevant_vars = [
        'ALLOWED_HOSTS',
        'TRUSTED_HOSTS', 
        'HOST_VALIDATION',
        'FASTAPI_HOST',
        'UVICORN_HOST',
        'DEBUG',
        'ENVIRONMENT'
    ]
    
    for var in relevant_vars:
        value = os.environ.get(var)
        if value:
            print(f"   {var}: {value}")
        else:
            print(f"   {var}: Not set")

def check_config_settings():
    """Check configuration settings"""
    
    print(f"\n⚙️ Checking Configuration Settings")
    print("=" * 50)
    
    try:
        from core.config import get_settings
        settings = get_settings()
        
        print(f"   APP_NAME: {settings.APP_NAME}")
        print(f"   DEBUG: {settings.DEBUG}")
        print(f"   ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
        print(f"   ALLOWED_HOSTS_LIST: {settings.ALLOWED_HOSTS_LIST}")
        
        # Check if ALLOWED_HOSTS_LIST is being used somewhere
        if hasattr(settings, 'ALLOWED_HOSTS_LIST') and settings.ALLOWED_HOSTS_LIST:
            print(f"   🚨 ALLOWED_HOSTS_LIST is set: {settings.ALLOWED_HOSTS_LIST}")
            print(f"   This might be used to automatically add TrustedHostMiddleware!")
        
    except Exception as e:
        print(f"❌ Error checking config: {e}")

def main():
    """Main debugging execution"""
    
    print("🔍 Middleware Injection Debugging")
    print("=" * 70)
    print("Tracing where TrustedHostMiddleware is being added")
    print("=" * 70)
    
    # Check environment
    check_environment_variables()
    
    # Check config
    check_config_settings()
    
    # Trace middleware additions
    trace_middleware_additions()

if __name__ == "__main__":
    main()
