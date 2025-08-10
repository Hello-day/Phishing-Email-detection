#!/usr/bin/env python3
"""
Simple API Test
Just test basic connectivity to the API
"""

import requests
import json

def test_basic_connectivity():
    """Test basic connectivity to the API"""
    
    print("🔄 Testing basic API connectivity...")
    
    # Test different endpoints
    endpoints = [
        "http://localhost:8000/",
        "http://localhost:8000/docs",
        "http://localhost:8000/api/v1/",
    ]
    
    for endpoint in endpoints:
        try:
            print(f"\n📡 Testing: {endpoint}")
            response = requests.get(endpoint, timeout=10)
            print(f"   Status: {response.status_code}")
            print(f"   Headers: {dict(response.headers)}")
            if response.text:
                print(f"   Response: {response.text[:200]}...")
            
        except Exception as e:
            print(f"   Error: {e}")

def test_login_endpoint():
    """Test the login endpoint specifically"""
    
    print("\n🔐 Testing login endpoint...")
    
    try:
        url = "http://localhost:8000/api/v1/auth/login"
        data = {
            "username": "admin@security-center.com",
            "password": "admin123"
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json"
        }
        
        print(f"   URL: {url}")
        print(f"   Data: {data}")
        print(f"   Headers: {headers}")
        
        response = requests.post(url, data=data, headers=headers, timeout=10)
        
        print(f"   Status: {response.status_code}")
        print(f"   Response Headers: {dict(response.headers)}")
        print(f"   Response: {response.text}")
        
    except Exception as e:
        print(f"   Error: {e}")

if __name__ == "__main__":
    test_basic_connectivity()
    test_login_endpoint()
