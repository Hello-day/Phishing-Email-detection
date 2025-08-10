#!/usr/bin/env python3
"""
Comprehensive User Functionality Test Script
Tests all user accounts, workflows, and admin-user interactions
"""

import requests
import json
import time
import sys
from datetime import datetime

# API Base URL
BASE_URL = "http://localhost:8000/api/v1"

# Test user accounts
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

class TestResults:
    def __init__(self):
        self.results = {
            'login_tests': {},
            'email_analysis_tests': {},
            'appeal_tests': {},
            'admin_tests': {},
            'role_access_tests': {},
            'overall_status': 'UNKNOWN'
        }
        
    def add_result(self, category, test_name, success, details=""):
        if category not in self.results:
            self.results[category] = {}
        self.results[category][test_name] = {
            'success': success,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        
    def print_summary(self):
        print("\n" + "="*70)
        print("🎯 COMPREHENSIVE FUNCTIONALITY TEST RESULTS")
        print("="*70)
        
        total_tests = 0
        passed_tests = 0
        
        for category, tests in self.results.items():
            if category == 'overall_status':
                continue
                
            print(f"\n📋 {category.replace('_', ' ').title()}:")
            print("-" * 40)
            
            for test_name, result in tests.items():
                status_icon = "✅" if result['success'] else "❌"
                print(f"  {status_icon} {test_name}: {'PASS' if result['success'] else 'FAIL'}")
                if result['details']:
                    print(f"     Details: {result['details']}")
                
                total_tests += 1
                if result['success']:
                    passed_tests += 1
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n📊 Overall Results:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {passed_tests}")
        print(f"   Failed: {total_tests - passed_tests}")
        print(f"   Success Rate: {success_rate:.1f}%")
        
        if success_rate >= 90:
            self.results['overall_status'] = 'EXCELLENT'
            print(f"🎉 Overall Status: EXCELLENT - System is production ready!")
        elif success_rate >= 75:
            self.results['overall_status'] = 'GOOD'
            print(f"✅ Overall Status: GOOD - System is functional with minor issues")
        elif success_rate >= 50:
            self.results['overall_status'] = 'FAIR'
            print(f"⚠️ Overall Status: FAIR - System needs attention")
        else:
            self.results['overall_status'] = 'POOR'
            print(f"❌ Overall Status: POOR - System has major issues")

def test_login(email, password, expected_role):
    """Test user login functionality"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": email,
                "password": password
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            user_info = data.get('user', {})
            
            if token and user_info.get('role') == expected_role:
                return True, f"Login successful, role: {user_info.get('role')}", token
            else:
                return False, f"Role mismatch: expected {expected_role}, got {user_info.get('role')}", None
        else:
            return False, f"Login failed: {response.status_code} - {response.text}", None
            
    except Exception as e:
        return False, f"Login error: {str(e)}", None

def test_email_analysis(token, email_content):
    """Test email analysis functionality"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(
            f"{BASE_URL}/analysis/analyze",
            json={
                "content": email_content,
                "include_explanation": True,
                "analysis_type": "detailed"
            },
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            risk_level = data.get('risk_level')
            risk_score = data.get('risk_score')
            analysis = data.get('analysis', {})
            
            if risk_level and risk_score is not None:
                return True, f"Analysis successful: {risk_level} risk ({risk_score:.2f})"
            else:
                return False, "Analysis response missing required fields"
        else:
            return False, f"Analysis failed: {response.status_code} - {response.text}"
            
    except Exception as e:
        return False, f"Analysis error: {str(e)}"

def test_appeal_submission(token, domain="suspicious-verification-site.com"):
    """Test appeal submission functionality"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        
        response = requests.post(
            f"{BASE_URL}/appeals/submit",
            json={
                "domain": domain,
                "appeal_type": "false_positive",
                "reason": "This appears to be a legitimate business email that was incorrectly flagged",
                "priority": "medium",
                "email_content": PHISHING_EMAIL_SAMPLE
            },
            headers=headers
        )
        
        if response.status_code == 201:
            data = response.json()
            appeal_id = data.get('appeal_id')
            
            if appeal_id:
                return True, f"Appeal submitted successfully: ID {appeal_id}", appeal_id
            else:
                return False, "Appeal response missing appeal_id"
        else:
            return False, f"Appeal submission failed: {response.status_code} - {response.text}"
            
    except Exception as e:
        return False, f"Appeal submission error: {str(e)}"

def test_admin_functionality(admin_token):
    """Test admin-specific functionality"""
    try:
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Test getting pending appeals
        response = requests.get(
            f"{BASE_URL}/appeals/admin/pending",
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            appeals = data.get('appeals', [])
            return True, f"Admin can access pending appeals: {len(appeals)} found"
        else:
            return False, f"Admin access failed: {response.status_code} - {response.text}"
            
    except Exception as e:
        return False, f"Admin functionality error: {str(e)}"

def test_role_based_access(user_token, admin_endpoint="/appeals/admin/pending"):
    """Test that regular users cannot access admin endpoints"""
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        response = requests.get(
            f"{BASE_URL}{admin_endpoint}",
            headers=headers
        )
        
        if response.status_code == 403:
            return True, "Access correctly denied for regular user"
        elif response.status_code == 401:
            return True, "Authentication required (expected)"
        else:
            return False, f"Unexpected access granted: {response.status_code}"
            
    except Exception as e:
        return False, f"Role access test error: {str(e)}"

def main():
    """Main test execution"""
    print("🚀 Starting Comprehensive User Functionality Tests")
    print("="*70)
    
    results = TestResults()
    tokens = {}
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    # Test 1: Login functionality for all users
    print("\n🔐 Testing User Login Functionality...")
    for account in TEST_ACCOUNTS:
        success, details, token = test_login(
            account['email'], 
            account['password'], 
            account['role']
        )
        
        test_name = f"{account['role']}_login"
        results.add_result('login_tests', test_name, success, details)
        
        if success and token:
            tokens[account['role']] = token
            print(f"✅ {account['description']}: Login successful")
        else:
            print(f"❌ {account['description']}: {details}")
    
    # Test 2: Email Analysis functionality
    print("\n📧 Testing Email Analysis Functionality...")
    for role in ['user', 'admin', 'security_analyst']:
        if role in tokens:
            success, details = test_email_analysis(tokens[role], PHISHING_EMAIL_SAMPLE)
            results.add_result('email_analysis_tests', f"{role}_analysis", success, details)
            
            if success:
                print(f"✅ {role.title()}: Email analysis working")
            else:
                print(f"❌ {role.title()}: {details}")
    
    # Test 3: Appeal submission functionality
    print("\n📝 Testing Appeal Submission...")
    appeal_ids = {}
    for role in ['user']:  # Only regular users should submit appeals
        if role in tokens:
            success, details, appeal_id = test_appeal_submission(tokens[role])
            results.add_result('appeal_tests', f"{role}_appeal_submission", success, details)
            
            if success and appeal_id:
                appeal_ids[role] = appeal_id
                print(f"✅ {role.title()}: Appeal submission working")
            else:
                print(f"❌ {role.title()}: {details}")
    
    # Test 4: Admin functionality
    print("\n🛡️ Testing Admin Functionality...")
    for role in ['admin', 'super_admin']:
        if role in tokens:
            success, details = test_admin_functionality(tokens[role])
            results.add_result('admin_tests', f"{role}_admin_access", success, details)
            
            if success:
                print(f"✅ {role.title()}: Admin functionality working")
            else:
                print(f"❌ {role.title()}: {details}")
    
    # Test 5: Role-based access control
    print("\n🔒 Testing Role-Based Access Control...")
    if 'user' in tokens:
        success, details = test_role_based_access(tokens['user'])
        results.add_result('role_access_tests', 'user_admin_access_denied', success, details)
        
        if success:
            print(f"✅ Access control: Regular user correctly denied admin access")
        else:
            print(f"❌ Access control: {details}")
    
    # Print comprehensive results
    results.print_summary()
    
    # Save results to file
    with open('test_results.json', 'w') as f:
        json.dump(results.results, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: test_results.json")
    
    return results.results['overall_status'] in ['EXCELLENT', 'GOOD']

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
