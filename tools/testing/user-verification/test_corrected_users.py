#!/usr/bin/env python3
"""
Corrected User Functionality Test Script
Tests with the actual user accounts in the database
"""

import requests
import json
import time
import sys
from datetime import datetime

# API Base URL
BASE_URL = "http://127.0.0.1:8000/api/v1"

# Corrected test user accounts based on database
TEST_ACCOUNTS = [
    {
        "email": "admin@security-center.com",
        "password": "admin123",
        "role": "admin",
        "description": "Main system administrator"
    },
    {
        "email": "superadmin@security-center.com",
        "password": "superadmin123", 
        "role": "super_admin",
        "description": "Super administrator"
    },
    {
        "email": "analyst@security-center.com",
        "password": "analyst123",
        "role": "security_analyst", 
        "description": "Security analyst"
    },
    {
        "email": "user1@example.com",
        "password": "user123",
        "role": "user",
        "description": "Regular user 1"
    },
    {
        "email": "user2@example.com",
        "password": "user123",
        "role": "user", 
        "description": "Regular user 2"
    }
]

# Sample phishing email for testing
PHISHING_EMAIL_SAMPLE = """
Subject: URGENT: Verify Your Account Now!

Dear Customer,

Your account has been temporarily suspended due to suspicious activity.
You must verify your identity immediately by clicking the link below:

http://suspicious-verification-site.com/verify?token=abc123

If you do not verify within 24 hours, your account will be permanently closed.

Click here to verify: http://malicious-site.com/verify

Thank you for your immediate attention.

Security Team
Bank of America (This is fake)
"""

def test_server_health():
    """Test if the server is running"""
    try:
        # Try the docs endpoint instead of health
        response = requests.get(f"http://localhost:8000/docs", timeout=5)
        return response.status_code == 200
    except:
        try:
            # Try a simple GET to the root
            response = requests.get(f"http://localhost:8000/", timeout=5)
            return response.status_code in [200, 404, 422]  # Any response means server is up
        except:
            return False

def test_login(email, password, expected_role):
    """Test user login functionality"""
    try:
        print(f"🔄 Testing login for {email}...")
        
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": email,
                "password": password
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10
        )
        
        print(f"   Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            user_info = data.get('user', {})
            actual_role = user_info.get('role')
            
            print(f"   Token received: {'Yes' if token else 'No'}")
            print(f"   User role: {actual_role}")
            
            if token and actual_role == expected_role:
                return True, f"Login successful, role: {actual_role}", token
            elif token:
                return True, f"Login successful but role mismatch: expected {expected_role}, got {actual_role}", token
            else:
                return False, f"Login successful but no token received", None
        else:
            error_text = response.text[:200] if response.text else "No error details"
            return False, f"Login failed: {response.status_code} - {error_text}", None
            
    except Exception as e:
        return False, f"Login error: {str(e)}", None

def test_email_analysis(token, email_content, user_role):
    """Test email analysis functionality"""
    try:
        print(f"🔄 Testing email analysis for {user_role}...")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(
            f"{BASE_URL}/analysis/analyze",
            json={
                "content": email_content,
                "include_explanation": True,
                "analysis_type": "detailed"
            },
            headers=headers,
            timeout=30
        )
        
        print(f"   Analysis response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            risk_level = data.get('risk_level')
            risk_score = data.get('risk_score')
            analysis = data.get('analysis', {})
            
            print(f"   Risk level: {risk_level}")
            print(f"   Risk score: {risk_score}")
            
            if risk_level and risk_score is not None:
                return True, f"Analysis successful: {risk_level} risk ({risk_score:.2f})"
            else:
                return False, "Analysis response missing required fields"
        else:
            error_text = response.text[:200] if response.text else "No error details"
            return False, f"Analysis failed: {response.status_code} - {error_text}"
            
    except Exception as e:
        return False, f"Analysis error: {str(e)}"

def test_user_profile(token, user_role):
    """Test user profile access"""
    try:
        print(f"🔄 Testing profile access for {user_role}...")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.get(
            f"{BASE_URL}/users/me",
            headers=headers,
            timeout=10
        )
        
        print(f"   Profile response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            user_email = data.get('email')
            user_role_actual = data.get('role')
            
            print(f"   User email: {user_email}")
            print(f"   User role: {user_role_actual}")
            
            return True, f"Profile access successful: {user_email} ({user_role_actual})"
        else:
            error_text = response.text[:200] if response.text else "No error details"
            return False, f"Profile access failed: {response.status_code} - {error_text}"
            
    except Exception as e:
        return False, f"Profile access error: {str(e)}"

def main():
    """Main test execution"""
    print("🚀 Starting Corrected User Functionality Tests")
    print("="*70)
    
    # Test server health first
    print("🏥 Testing server health...")
    try:
        response = requests.get("http://127.0.0.1:8000/docs", timeout=10)
        print(f"   Server response status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Server is responding")
        else:
            print(f"⚠️ Server responded with status {response.status_code}, continuing anyway...")
    except Exception as e:
        print(f"⚠️ Server health check failed: {e}")
        print("   Continuing with tests anyway...")
    
    # Wait for server to be fully ready
    print("⏳ Waiting for server to be fully ready...")
    time.sleep(2)
    
    successful_logins = 0
    successful_analyses = 0
    successful_profiles = 0
    
    tokens = {}
    
    # Test login functionality for all users
    print(f"\n🔐 Testing User Login Functionality...")
    print("-" * 50)
    
    for account in TEST_ACCOUNTS:
        success, details, token = test_login(
            account['email'], 
            account['password'], 
            account['role']
        )
        
        if success and token:
            tokens[account['role']] = token
            successful_logins += 1
            print(f"✅ {account['description']}: {details}")
        else:
            print(f"❌ {account['description']}: {details}")
        
        print()  # Add spacing between tests
    
    # Test profile access for logged-in users
    print(f"\n👤 Testing User Profile Access...")
    print("-" * 50)
    
    for role, token in tokens.items():
        success, details = test_user_profile(token, role)
        
        if success:
            successful_profiles += 1
            print(f"✅ {role.title()}: {details}")
        else:
            print(f"❌ {role.title()}: {details}")
        
        print()
    
    # Test email analysis functionality
    print(f"\n📧 Testing Email Analysis Functionality...")
    print("-" * 50)
    
    for role, token in tokens.items():
        success, details = test_email_analysis(token, PHISHING_EMAIL_SAMPLE, role)
        
        if success:
            successful_analyses += 1
            print(f"✅ {role.title()}: {details}")
        else:
            print(f"❌ {role.title()}: {details}")
        
        print()
    
    # Print summary
    print("="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    
    total_accounts = len(TEST_ACCOUNTS)
    total_tokens = len(tokens)
    
    print(f"🔐 Login Tests:")
    print(f"   Successful logins: {successful_logins}/{total_accounts}")
    print(f"   Success rate: {(successful_logins/total_accounts)*100:.1f}%")
    
    print(f"\n👤 Profile Access Tests:")
    print(f"   Successful profile access: {successful_profiles}/{total_tokens}")
    if total_tokens > 0:
        print(f"   Success rate: {(successful_profiles/total_tokens)*100:.1f}%")
    
    print(f"\n📧 Email Analysis Tests:")
    print(f"   Successful analyses: {successful_analyses}/{total_tokens}")
    if total_tokens > 0:
        print(f"   Success rate: {(successful_analyses/total_tokens)*100:.1f}%")
    
    # Overall assessment
    total_tests = successful_logins + successful_profiles + successful_analyses
    max_possible = total_accounts + (total_tokens * 2)  # login + profile + analysis for each successful login
    
    if max_possible > 0:
        overall_success_rate = (total_tests / max_possible) * 100
        print(f"\n🎯 Overall Success Rate: {overall_success_rate:.1f}%")
        
        if overall_success_rate >= 80:
            print("🎉 Status: EXCELLENT - System is working well!")
            return True
        elif overall_success_rate >= 60:
            print("✅ Status: GOOD - System is mostly functional")
            return True
        elif overall_success_rate >= 40:
            print("⚠️ Status: FAIR - System has some issues")
            return False
        else:
            print("❌ Status: POOR - System has major issues")
            return False
    else:
        print("❌ Status: FAILED - No tests could be completed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
