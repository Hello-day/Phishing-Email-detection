#!/usr/bin/env python3
"""
Test API Endpoints Script
Tests both authentication and email analysis functionality
"""

import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_authentication():
    """Test user authentication"""
    print("🔐 Testing Authentication...")
    print("-" * 40)
    
    # Test login
    login_data = {
        "username": "admin@security-center.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token_data = response.json()
            print("✅ Authentication successful!")
            print(f"📧 User: {token_data['user']['email']}")
            print(f"👑 Role: {token_data['user']['role']}")
            print(f"🔑 Token: {token_data['access_token'][:50]}...")
            return token_data['access_token']
        else:
            print(f"❌ Authentication failed: {response.status_code}")
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None

def test_email_analysis(token):
    """Test email analysis functionality"""
    print("\n📧 Testing Email Analysis...")
    print("-" * 40)
    
    # Sample phishing email content
    email_content = """
    Subject: Urgent: Your Account Will Be Suspended
    
    Dear Customer,
    
    Your account has been flagged for suspicious activity. 
    Click here immediately to verify your account or it will be suspended:
    http://fake-bank-security.com/verify-now
    
    Enter your username and password to continue.
    
    Best regards,
    Security Team
    """
    
    analysis_data = {
        "email_content": email_content,
        "include_explanation": True,
        "explanation_type": "detailed",
        "store_result": True
    }
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/analysis/analyze",
            json=analysis_data,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Email analysis successful!")
            print(f"🚨 Is Phishing: {result['is_phishing']}")
            print(f"📊 Confidence: {result['confidence']:.2%}")
            print(f"⚠️ Threat Level: {result['threat_level']}")
            print(f"🎯 Risk Level: {result['risk_level']}")
            print(f"⏱️ Processing Time: {result['processing_time']:.3f}s")
            
            if result.get('explanation'):
                print(f"🧠 AI Explanation: {result['explanation'][:200]}...")
            
            return True
        else:
            print(f"❌ Email analysis failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Email analysis error: {e}")
        return False

def test_system_status(token):
    """Test system status endpoint"""
    print("\n🔧 Testing System Status...")
    print("-" * 40)
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/analysis/status",
            headers=headers
        )
        
        if response.status_code == 200:
            status = response.json()
            print("✅ System status retrieved!")
            print(f"🤖 AI Models Available: {status['ai_models_available']}")
            print(f"📈 System Load: {status.get('system_load', {})}")
            return True
        else:
            print(f"❌ System status failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ System status error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 API Endpoint Testing")
    print("=" * 50)
    
    # Test authentication
    token = test_authentication()
    if not token:
        print("💥 Authentication failed - cannot continue with other tests")
        sys.exit(1)
    
    # Test email analysis
    analysis_success = test_email_analysis(token)
    
    # Test system status
    status_success = test_system_status(token)
    
    # Summary
    print("\n📋 Test Summary")
    print("=" * 50)
    print(f"🔐 Authentication: ✅ PASSED")
    print(f"📧 Email Analysis: {'✅ PASSED' if analysis_success else '❌ FAILED'}")
    print(f"🔧 System Status: {'✅ PASSED' if status_success else '❌ FAILED'}")
    
    if analysis_success and status_success:
        print("\n🎉 All tests passed! The API is working correctly.")
        return 0
    else:
        print("\n⚠️ Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
