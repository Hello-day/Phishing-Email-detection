#!/usr/bin/env python3
"""
Debug API responses to understand the actual format
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_login():
    """Test admin login and get access token"""
    print("🔐 Testing Admin Login...")
    
    login_data = {
        "username": "admin@security-center.com",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Admin login successful")
        return result.get("access_token")
    else:
        print(f"❌ Admin login failed: {response.status_code} - {response.text}")
        return None

def debug_security_api(token):
    """Debug security API responses"""
    print("\n🛡️ Debugging Security API...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test blacklist endpoint
    print("\n--- Testing Blacklist Endpoint ---")
    response = requests.get(f"{BASE_URL}/security/blacklist", headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"Response Type: {type(data)}")
            print(f"Response Content: {json.dumps(data, indent=2, default=str)}")
        except Exception as e:
            print(f"JSON Parse Error: {e}")
            print(f"Raw Response: {response.text}")
    else:
        print(f"Error Response: {response.text}")

def debug_audit_api(token):
    """Debug audit API responses"""
    print("\n📊 Debugging Audit API...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test audit stats endpoint
    print("\n--- Testing Audit Stats Endpoint ---")
    response = requests.get(f"{BASE_URL}/audit/stats", headers=headers)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
        except Exception as e:
            print(f"JSON Parse Error: {e}")
            print(f"Raw Response: {response.text}")
    else:
        print(f"Error Response: {response.text}")

def debug_models_api(token):
    """Debug models API responses"""
    print("\n🤖 Debugging Models API...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test models endpoint
    print("\n--- Testing Models Endpoint ---")
    response = requests.get(f"{BASE_URL}/models/", headers=headers)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2, default=str)}")
        except Exception as e:
            print(f"JSON Parse Error: {e}")
            print(f"Raw Response: {response.text}")
    else:
        print(f"Error Response: {response.text}")

def main():
    """Run debug tests"""
    print("🔍 Starting API Debug Tests")
    print("=" * 60)
    
    # Test login and get token
    token = test_login()
    if not token:
        print("❌ Cannot proceed without valid token")
        return
    
    # Debug all problematic APIs
    debug_security_api(token)
    debug_audit_api(token)
    debug_models_api(token)

if __name__ == "__main__":
    main()
