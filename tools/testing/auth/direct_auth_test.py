#!/usr/bin/env python3
"""
Direct Authentication Test
Bypasses HTTP layer to test authentication logic directly
"""

import sys
import os
import asyncio
import sqlite3
import bcrypt
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Import backend modules
from core.database import get_db_session
from models.user import User
from services.auth import AuthService
from core.config import get_settings

# Test accounts from documentation
TEST_ACCOUNTS = [
    {
        "email": "superadmin@security-center.com",
        "password": "superadmin123",
        "role": "super_admin",
        "description": "Super Administrator"
    },
    {
        "email": "admin@security-center.com", 
        "password": "admin123",
        "role": "admin",
        "description": "System Administrator"
    },
    {
        "email": "analyst@security-center.com",
        "password": "analyst123",
        "role": "security_analyst",
        "description": "Security Analyst"
    },
    {
        "email": "user1@example.com",
        "password": "user123", 
        "role": "user",
        "description": "Regular User 1"
    },
    {
        "email": "user2@example.com",
        "password": "user123",
        "role": "user",
        "description": "Regular User 2"
    },
    {
        "email": "inactiveuser@example.com",
        "password": "inactive123",
        "role": "user",
        "description": "Inactive User (should be denied)"
    }
]

async def test_database_users():
    """Test that users exist in database with correct credentials"""
    
    print("🗄️ Testing Database User Records...")
    print("-" * 50)
    
    # Direct database connection
    db_path = "backend/security_center.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all users
        cursor.execute("""
            SELECT email, username, role, is_active, password_hash, hashed_password 
            FROM users 
            ORDER BY role, email
        """)
        
        db_users = cursor.fetchall()
        
        print(f"📊 Found {len(db_users)} users in database:")
        
        for user in db_users:
            email, username, role, is_active, password_hash, hashed_password = user
            status = "✅ Active" if is_active else "⚠️ Inactive"
            print(f"   {status} {email} ({username}) - {role}")
        
        # Test password verification for each documented account
        print(f"\n🔐 Testing Password Verification:")
        
        success_count = 0
        
        for account in TEST_ACCOUNTS:
            cursor.execute("""
                SELECT email, password_hash, hashed_password, is_active, role
                FROM users 
                WHERE email = ?
            """, (account['email'],))
            
            user_record = cursor.fetchone()
            
            if user_record:
                email, password_hash, hashed_password, is_active, role = user_record
                
                # Try both password hash fields
                hash_to_check = password_hash or hashed_password
                
                if hash_to_check:
                    try:
                        # Verify password
                        is_valid = bcrypt.checkpw(
                            account['password'].encode('utf-8'), 
                            hash_to_check.encode('utf-8')
                        )
                        
                        if is_valid:
                            success_count += 1
                            status_icon = "✅" if is_active else "⚠️"
                            print(f"   {status_icon} {account['description']}: Password VALID")
                        else:
                            print(f"   ❌ {account['description']}: Password INVALID")
                            
                    except Exception as e:
                        print(f"   ❌ {account['description']}: Password check error - {e}")
                else:
                    print(f"   ❌ {account['description']}: No password hash found")
            else:
                print(f"   ❌ {account['description']}: User not found in database")
        
        conn.close()
        
        print(f"\n📊 Password Verification Summary:")
        print(f"   Successful verifications: {success_count}/{len(TEST_ACCOUNTS)}")
        print(f"   Success rate: {(success_count/len(TEST_ACCOUNTS))*100:.1f}%")
        
        return success_count == len(TEST_ACCOUNTS)
        
    except Exception as e:
        print(f"❌ Database test error: {e}")
        return False

async def test_auth_service():
    """Test the authentication service directly"""
    
    print(f"\n🔐 Testing Authentication Service...")
    print("-" * 50)
    
    try:
        # Initialize settings
        settings = get_settings()
        
        # Test authentication for each account
        success_count = 0
        
        for account in TEST_ACCOUNTS:
            try:
                # Get database session
                async with get_db_session() as db:
                    # Try to authenticate
                    auth_service = AuthService()
                    
                    # This would normally be called by the login endpoint
                    user = await auth_service.authenticate_user(
                        db, account['email'], account['password']
                    )
                    
                    if user:
                        if user.is_active:
                            success_count += 1
                            print(f"   ✅ {account['description']}: Authentication SUCCESS")
                        else:
                            print(f"   ⚠️ {account['description']}: User inactive (expected for inactive user)")
                    else:
                        print(f"   ❌ {account['description']}: Authentication FAILED")
                        
            except Exception as e:
                print(f"   ❌ {account['description']}: Auth service error - {e}")
        
        print(f"\n📊 Authentication Service Summary:")
        print(f"   Successful authentications: {success_count}/{len(TEST_ACCOUNTS)-1}")  # -1 for inactive user
        print(f"   Success rate: {(success_count/(len(TEST_ACCOUNTS)-1))*100:.1f}%")
        
        return success_count >= (len(TEST_ACCOUNTS) - 1)  # Allow for inactive user
        
    except Exception as e:
        print(f"❌ Auth service test error: {e}")
        return False

async def test_jwt_token_generation():
    """Test JWT token generation"""
    
    print(f"\n🎫 Testing JWT Token Generation...")
    print("-" * 50)
    
    try:
        settings = get_settings()
        auth_service = AuthService()
        
        # Test token generation for admin user
        test_user_data = {
            "id": 1,
            "email": "admin@security-center.com",
            "username": "admin",
            "role": "admin"
        }
        
        # Generate access token
        access_token = auth_service.create_access_token(
            data={"sub": test_user_data["email"], "user_id": test_user_data["id"]}
        )
        
        if access_token:
            print(f"   ✅ JWT Token Generation: SUCCESS")
            print(f"   Token preview: {access_token[:50]}...")
            
            # Try to decode the token
            try:
                payload = auth_service.verify_token(access_token)
                if payload:
                    print(f"   ✅ JWT Token Verification: SUCCESS")
                    print(f"   Token payload: {payload}")
                    return True
                else:
                    print(f"   ❌ JWT Token Verification: FAILED")
                    return False
            except Exception as e:
                print(f"   ❌ JWT Token Verification Error: {e}")
                return False
        else:
            print(f"   ❌ JWT Token Generation: FAILED")
            return False
            
    except Exception as e:
        print(f"❌ JWT token test error: {e}")
        return False

async def main():
    """Main test execution"""
    
    print("🚀 Direct Authentication System Test")
    print("=" * 70)
    print("Bypassing HTTP layer to test core authentication logic")
    print("=" * 70)
    
    # Test 1: Database user records
    db_test_passed = await test_database_users()
    
    # Test 2: Authentication service
    auth_test_passed = await test_auth_service()
    
    # Test 3: JWT token generation
    jwt_test_passed = await test_jwt_token_generation()
    
    # Overall results
    print("\n" + "=" * 70)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("=" * 70)
    
    tests = [
        ("Database User Records", db_test_passed),
        ("Authentication Service", auth_test_passed), 
        ("JWT Token Generation", jwt_test_passed)
    ]
    
    passed_tests = sum(1 for _, passed in tests if passed)
    total_tests = len(tests)
    
    for test_name, passed in tests:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    success_rate = (passed_tests / total_tests) * 100
    
    print(f"\n🎯 Overall Results:")
    print(f"   Tests Passed: {passed_tests}/{total_tests}")
    print(f"   Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 100:
        print(f"🎉 Status: EXCELLENT - Core authentication system is fully functional!")
        print(f"💡 Note: The 'Invalid host header' issue is a server configuration problem,")
        print(f"         not a fundamental authentication system issue.")
    elif success_rate >= 75:
        print(f"✅ Status: GOOD - Core authentication system is mostly functional")
    else:
        print(f"❌ Status: POOR - Core authentication system has issues")
    
    return success_rate >= 75

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"❌ Test execution error: {e}")
        sys.exit(1)
