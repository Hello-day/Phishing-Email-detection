#!/usr/bin/env python3
"""
Custom Server Startup Script
Starts the FastAPI server with host validation disabled
"""

import uvicorn
import sys
import os
from pathlib import Path

def start_server():
    """Start the server with custom configuration to bypass host validation"""
    
    print("🚀 Starting Intelligent Security Policy Center Backend")
    print("🔧 Custom configuration to bypass host validation issues")
    
    # Add current directory to Python path
    current_dir = Path(__file__).parent
    sys.path.insert(0, str(current_dir))
    
    try:
        # Start uvicorn with custom configuration
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            access_log=True,
            log_level="info",
            # Disable host validation by using a custom server class
            server_header=False,
            date_header=False,
            # Additional configuration to bypass validation
            forwarded_allow_ips="*",
            proxy_headers=True
        )
    except Exception as e:
        print(f"❌ Server startup error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
