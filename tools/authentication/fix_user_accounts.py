#!/usr/bin/env python3
"""
Fix User Accounts Script
Ensures all documented test accounts exist with correct credentials
"""

import sqlite3
import bcrypt
import sys
from datetime import datetime

# Database path (adjusted for tools/authentication/ location)
DB_PATH = "../../backend/security_center.db"

# Documented test accounts from COMPREHENSIVE_PROJECT_DOCUMENTATION.md
TEST_ACCOUNTS = [
    {
        "email": "superadmin@security-center.com",
        "username": "superadmin",
        "password": "superadmin123",
        "role": "super_admin",
        "is_active": True,
        "status": "active"
    },
    {
        "email": "admin@security-center.com", 
        "username": "admin",
        "password": "admin123",
        "role": "admin",
        "is_active": True,
        "status": "active"
    },
    {
        "email": "analyst@security-center.com",
        "username": "analyst", 
        "password": "analyst123",
        "role": "security_analyst",
        "is_active": True,
        "status": "active"
    },
    {
        "email": "user1@example.com",
        "username": "user1",
        "password": "user123", 
        "role": "user",
        "is_active": True,
        "status": "active"
    },
    {
        "email": "user2@example.com",
        "username": "user2",
        "password": "user123",
        "role": "user", 
        "is_active": True,
        "status": "active"
    },
    {
        "email": "inactiveuser@example.com",
        "username": "inactiveuser",
        "password": "inactive123",
        "role": "user",
        "is_active": False,
        "status": "inactive"
    }
]

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def fix_user_accounts():
    """Fix user accounts to match documentation"""
    
    print("🔧 Fixing user accounts to match documentation...")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # First, let's see what accounts currently exist
        cursor.execute("SELECT email, username, role, is_active FROM users")
        existing_users = cursor.fetchall()
        
        print(f"\n📊 Current accounts in database:")
        for user in existing_users:
            print(f"   - {user[0]} ({user[1]}) - {user[2]} - {'Active' if user[3] else 'Inactive'}")
        
        print(f"\n🎯 Target accounts from documentation:")
        for account in TEST_ACCOUNTS:
            print(f"   - {account['email']} ({account['username']}) - {account['role']} - {'Active' if account['is_active'] else 'Inactive'}")
        
        # Update or create each documented account
        updated_count = 0
        created_count = 0
        
        for account in TEST_ACCOUNTS:
            # Check if user exists
            cursor.execute("SELECT id, email FROM users WHERE email = ?", (account['email'],))
            existing_user = cursor.fetchone()
            
            # Hash the password
            hashed_password = hash_password(account['password'])
            current_time = datetime.utcnow().isoformat()
            
            if existing_user:
                # Update existing user
                cursor.execute("""
                    UPDATE users SET
                        username = ?,
                        password_hash = ?,
                        hashed_password = ?,
                        role = ?,
                        status = ?,
                        is_active = ?
                    WHERE email = ?
                """, (
                    account['username'],
                    hashed_password,
                    hashed_password,
                    account['role'],
                    account['status'],
                    account['is_active'],
                    account['email']
                ))
                updated_count += 1
                print(f"✅ Updated: {account['email']}")
                
            else:
                # Create new user
                cursor.execute("""
                    INSERT INTO users (
                        email, username, password_hash, hashed_password, role, status,
                        is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    account['email'],
                    account['username'],
                    hashed_password,
                    hashed_password,
                    account['role'],
                    account['status'],
                    account['is_active']
                ))
                created_count += 1
                print(f"✅ Created: {account['email']}")
        
        # Commit changes
        conn.commit()
        
        print(f"\n📊 Summary:")
        print(f"   Updated accounts: {updated_count}")
        print(f"   Created accounts: {created_count}")
        print(f"   Total documented accounts: {len(TEST_ACCOUNTS)}")
        
        # Verify the accounts
        print(f"\n🔍 Verification - Final account status:")
        for account in TEST_ACCOUNTS:
            cursor.execute("""
                SELECT email, username, role, is_active, status 
                FROM users WHERE email = ?
            """, (account['email'],))
            user = cursor.fetchone()
            
            if user:
                status_icon = "✅" if user[3] else "⚠️"
                print(f"   {status_icon} {user[0]} - {user[2]} - {user[4]}")
            else:
                print(f"   ❌ {account['email']} - NOT FOUND")
        
        conn.close()
        
        print(f"\n🎉 User account fix completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing user accounts: {e}")
        return False

def test_password_hashing():
    """Test that password hashing is working correctly"""
    
    print(f"\n🔐 Testing password hashing...")
    
    test_password = "admin123"
    hashed = hash_password(test_password)
    
    # Verify the hash
    is_valid = bcrypt.checkpw(test_password.encode('utf-8'), hashed.encode('utf-8'))
    
    print(f"   Test password: {test_password}")
    print(f"   Hashed: {hashed[:50]}...")
    print(f"   Verification: {'✅ PASS' if is_valid else '❌ FAIL'}")
    
    return is_valid

if __name__ == "__main__":
    print("🚀 User Account Fix Script")
    print("=" * 50)
    
    # Test password hashing first
    if not test_password_hashing():
        print("❌ Password hashing test failed!")
        sys.exit(1)
    
    # Fix user accounts
    if fix_user_accounts():
        print("\n✅ All user accounts are now properly configured!")
        sys.exit(0)
    else:
        print("\n❌ Failed to fix user accounts!")
        sys.exit(1)
