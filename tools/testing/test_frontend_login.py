#!/usr/bin/env python3
"""
Frontend Login Integration Test
Tests the frontend-backend login integration through the proxy
"""

import requests
import json
import time

def test_frontend_backend_integration():
    """Test frontend-backend integration through Vite proxy"""
    
    print("🔗 Testing Frontend-Backend Integration")
    print("=" * 60)
    
    # Test endpoints
    frontend_url = "http://localhost:3005"
    proxy_api_url = f"{frontend_url}/api/v1"
    
    print(f"🌐 Frontend URL: {frontend_url}")
    print(f"🔌 Proxy API URL: {proxy_api_url}")
    
    # Test 1: Frontend accessibility
    print(f"\n📱 Testing Frontend Accessibility...")
    try:
        response = requests.get(frontend_url, timeout=10)
        if response.status_code == 200:
            print(f"   ✅ Frontend accessible at {frontend_url}")
        else:
            print(f"   ⚠️ Frontend returned status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Frontend not accessible: {e}")
        return False
    
    # Test 2: API proxy functionality
    print(f"\n🔌 Testing API Proxy...")
    try:
        # Test root API endpoint through proxy
        response = requests.get(f"{proxy_api_url}/", timeout=10)
        print(f"   API Root Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   ✅ API proxy working correctly")
            print(f"   Response: {response.text[:100]}...")
        else:
            print(f"   ⚠️ API proxy returned: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ API proxy error: {e}")
    
    # Test 3: Login endpoint through proxy
    print(f"\n🔐 Testing Login Endpoint Through Proxy...")
    
    test_credentials = [
        {
            "username": "admin@security-center.com",
            "password": "admin123",
            "description": "Admin Account"
        },
        {
            "username": "superadmin@security-center.com", 
            "password": "superadmin123",
            "description": "Super Admin Account"
        }
    ]
    
    for cred in test_credentials:
        print(f"\n   🧪 Testing {cred['description']}...")
        
        try:
            # Prepare form data (matching frontend format)
            form_data = {
                'username': cred['username'],
                'password': cred['password']
            }
            
            # Test login through proxy
            response = requests.post(
                f"{proxy_api_url}/auth/login",
                data=form_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=10
            )
            
            print(f"      Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    if 'access_token' in result:
                        print(f"      ✅ Login successful!")
                        print(f"      Token: {result['access_token'][:50]}...")
                        print(f"      User: {result.get('user', {}).get('email', 'N/A')}")
                        return True
                    else:
                        print(f"      ⚠️ Login response missing token")
                        print(f"      Response: {result}")
                except json.JSONDecodeError:
                    print(f"      ⚠️ Invalid JSON response")
                    print(f"      Response: {response.text}")
            else:
                print(f"      ❌ Login failed")
                print(f"      Response: {response.text}")
                
        except Exception as e:
            print(f"      ❌ Login test error: {e}")
    
    return False

def test_direct_backend():
    """Test direct backend connection for comparison"""
    
    print(f"\n🔧 Testing Direct Backend Connection (for comparison)...")
    
    backend_url = "http://localhost:8000/api/v1"
    
    try:
        # Test direct backend login
        form_data = {
            'username': 'admin@security-center.com',
            'password': 'admin123'
        }
        
        response = requests.post(
            f"{backend_url}/auth/login",
            data=form_data,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )
        
        print(f"   Direct Backend Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"   ✅ Direct backend login works")
        else:
            print(f"   ❌ Direct backend login failed")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Direct backend error: {e}")

def main():
    """Main test execution"""
    
    print("🧪 Frontend Login Integration Test")
    print("=" * 70)
    print("Testing frontend-backend communication through Vite proxy")
    print("=" * 70)
    
    # Wait a moment for services to be ready
    print("⏳ Waiting for services to be ready...")
    time.sleep(2)
    
    # Test frontend-backend integration
    integration_success = test_frontend_backend_integration()
    
    # Test direct backend for comparison
    test_direct_backend()
    
    # Summary
    print(f"\n" + "=" * 70)
    print(f"📊 TEST SUMMARY")
    print(f"=" * 70)
    
    if integration_success:
        print(f"🎉 SUCCESS: Frontend-backend integration is working!")
        print(f"✅ Users can now log in through the frontend at http://localhost:3005/login")
        print(f"✅ API proxy is correctly forwarding requests to the backend")
        print(f"✅ Authentication system is fully functional")
    else:
        print(f"❌ ISSUES: Frontend-backend integration has problems")
        print(f"🔧 Check the following:")
        print(f"   - Frontend server running on port 3005")
        print(f"   - Backend server running on port 8000") 
        print(f"   - Vite proxy configuration")
        print(f"   - API client configuration")
    
    return integration_success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
