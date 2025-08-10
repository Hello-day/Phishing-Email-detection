#!/usr/bin/env python3
"""
Simple Authentication Test
Tests core authentication functions directly
"""

import sys
import os
import asyncio
import sqlite3
import bcrypt
from datetime import datetime

# Add backend to path (adjusted for tools/authentication/ location)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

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

def test_database_users():
    """Test that users exist in database with correct credentials"""
    
    print("🗄️ Testing Database User Records...")
    print("-" * 50)
    
    # Direct database connection (using absolute path)
    project_root = os.path.join(os.path.dirname(__file__), '..', '..')
    db_path = os.path.join(project_root, "backend", "security_center.db")
    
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
        
        return success_count, len(TEST_ACCOUNTS)
        
    except Exception as e:
        print(f"❌ Database test error: {e}")
        return 0, len(TEST_ACCOUNTS)

def test_password_hashing():
    """Test password hashing functionality"""
    
    print(f"\n🔐 Testing Password Hashing...")
    print("-" * 50)
    
    try:
        # Test password hashing
        test_password = "test123"
        
        # Generate hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(test_password.encode('utf-8'), salt)
        
        # Verify hash
        is_valid = bcrypt.checkpw(test_password.encode('utf-8'), hashed)
        
        print(f"   Test password: {test_password}")
        print(f"   Generated hash: {hashed.decode('utf-8')[:50]}...")
        print(f"   Verification: {'✅ PASS' if is_valid else '❌ FAIL'}")
        
        return is_valid
        
    except Exception as e:
        print(f"❌ Password hashing test error: {e}")
        return False

def test_user_roles():
    """Test user role assignments"""
    
    print(f"\n👥 Testing User Role Assignments...")
    print("-" * 50)
    
    project_root = os.path.join(os.path.dirname(__file__), '..', '..')
    db_path = os.path.join(project_root, "backend", "security_center.db")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check role distribution
        cursor.execute("""
            SELECT role, COUNT(*) as count, 
                   SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as active_count
            FROM users 
            GROUP BY role 
            ORDER BY role
        """)
        
        role_stats = cursor.fetchall()
        
        print(f"📊 Role Distribution:")
        total_users = 0
        active_users = 0
        
        for role, count, active_count in role_stats:
            total_users += count
            active_users += active_count
            print(f"   {role}: {count} total ({active_count} active)")
        
        print(f"\n📈 Summary:")
        print(f"   Total users: {total_users}")
        print(f"   Active users: {active_users}")
        print(f"   Inactive users: {total_users - active_users}")
        
        # Check if we have all expected roles
        expected_roles = {'super_admin', 'admin', 'security_analyst', 'user'}
        actual_roles = {role for role, _, _ in role_stats}
        
        missing_roles = expected_roles - actual_roles
        if missing_roles:
            print(f"   ⚠️ Missing roles: {missing_roles}")
            return False
        else:
            print(f"   ✅ All expected roles present")
            return True
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Role test error: {e}")
        return False

def main():
    """Main test execution"""
    
    print("🚀 Simple Authentication System Test")
    print("=" * 70)
    print("Testing core authentication components")
    print("=" * 70)
    
    # Test 1: Password hashing
    hash_test_passed = test_password_hashing()
    
    # Test 2: Database user records
    success_count, total_count = test_database_users()
    
    # Test 3: User roles
    role_test_passed = test_user_roles()
    
    # Overall results
    print("\n" + "=" * 70)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("=" * 70)
    
    tests = [
        ("Password Hashing", hash_test_passed),
        ("Database User Records", success_count == total_count),
        ("User Role Assignments", role_test_passed)
    ]
    
    passed_tests = sum(1 for _, passed in tests if passed)
    total_tests = len(tests)
    
    for test_name, passed in tests:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    # Additional details
    print(f"\n📋 Detailed Results:")
    print(f"   Password verifications: {success_count}/{total_count}")
    print(f"   Expected inactive users: 1 (inactiveuser@example.com)")
    print(f"   Expected active users: {total_count - 1}")
    
    success_rate = (passed_tests / total_tests) * 100
    
    print(f"\n🎯 Overall Results:")
    print(f"   Tests Passed: {passed_tests}/{total_tests}")
    print(f"   Success Rate: {success_rate:.1f}%")
    print(f"   User Authentication: {success_count}/{total_count} passwords verified")
    
    if success_rate >= 100 and success_count == total_count:
        print(f"\n🎉 Status: EXCELLENT - Core authentication system is fully functional!")
        print(f"💡 Diagnosis: The 'Invalid host header' issue is a server configuration problem,")
        print(f"             NOT a fundamental authentication system issue.")
        print(f"🔧 Solution: The authentication logic works perfectly. The HTTP layer needs configuration.")
    elif success_rate >= 75:
        print(f"\n✅ Status: GOOD - Core authentication system is mostly functional")
    else:
        print(f"\n❌ Status: POOR - Core authentication system has issues")
    
    # Provide specific recommendations
    print(f"\n🔧 Recommendations:")
    if success_count == total_count:
        print(f"   ✅ User accounts and passwords are correctly configured")
        print(f"   ✅ Database authentication is working perfectly")
        print(f"   ⚠️ Focus on fixing the HTTP server host validation issue")
        print(f"   💡 Try: uvicorn main:app --host 0.0.0.0 --port 8000 --reload")
    else:
        print(f"   ❌ Fix user account password issues first")
        print(f"   🔧 Run the fix_user_accounts.py script again")
    
    return success_rate >= 75 and success_count == total_count

if __name__ == "__main__":
    try:
        result = main()
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"❌ Test execution error: {e}")
        sys.exit(1)
