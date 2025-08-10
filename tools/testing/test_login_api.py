#!/usr/bin/env python3
"""
Test Login API Script
Test the authentication endpoints directly
"""

import requests
import json
from urllib.parse import urlencode

def test_login_api():
    """Test the login API endpoint"""
    
    print("🔍 Testing Login API")
    print("=" * 50)
    
    # Test credentials
    test_accounts = [
        {
            "email": "admin@security-center.com",
            "password": "admin123",
            "description": "Admin Account"
        },
        {
            "email": "superadmin@security-center.com", 
            "password": "superadmin123",
            "description": "Super Admin Account"
        },
        {
            "email": "user1@example.com",
            "password": "user123",
            "description": "Regular User Account"
        }
    ]
    
    base_url = "http://127.0.0.1:8000"
    
    # Test if backend is running
    try:
        health_response = requests.get(f"{base_url}/health", timeout=5)
        print(f"✅ Backend health check: {health_response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend not accessible: {e}")
        print("Please start the backend server first:")
        print("cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000")
        return False
    
    # Test login for each account
    for account in test_accounts:
        print(f"\n🔐 Testing {account['description']}")
        print(f"   Email: {account['email']}")
        
        # Prepare form data (OAuth2PasswordRequestForm format)
        form_data = {
            'username': account['email'],
            'password': account['password']
        }
        
        try:
            # Send login request
            response = requests.post(
                f"{base_url}/api/v1/auth/login",
                data=form_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=10
            )
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Login successful!")
                print(f"   Token: {data.get('access_token', 'N/A')[:50]}...")
                print(f"   User: {data.get('user', {}).get('email', 'N/A')}")
                print(f"   Role: {data.get('user', {}).get('role', 'N/A')}")
                
                # Test token verification
                token = data.get('access_token')
                if token:
                    verify_response = requests.get(
                        f"{base_url}/api/v1/auth/verify",
                        headers={'Authorization': f'Bearer {token}'},
                        timeout=5
                    )
                    print(f"   Token verification: {verify_response.status_code}")
                    
            else:
                print(f"   ❌ Login failed!")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                    
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Request failed: {e}")
    
    return True

if __name__ == "__main__":
    test_login_api()
