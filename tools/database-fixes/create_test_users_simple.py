#!/usr/bin/env python3
"""
Create Test Users Script - Simple Version
Creates test user accounts using direct SQL for compatibility
"""

import sqlite3
import sys
import os
from datetime import datetime
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# Database path (adjusted for tools/database-fixes/ location)
DB_PATH = "../../backend/security_center.db"

# Test user accounts
TEST_USERS = [
    {
        "email": "admin@security-center.com",
        "username": "admin",
        "password": "admin123",
        "first_name": "System",
        "last_name": "Administrator",
        "role": "admin",
        "status": "active",
        "description": "Main system administrator account"
    },
    {
        "email": "superadmin@security-center.com", 
        "username": "superadmin",
        "password": "superadmin123",
        "first_name": "Super",
        "last_name": "Administrator",
        "role": "super_admin",
        "status": "active",
        "description": "Super administrator with full system access"
    },
    {
        "email": "analyst@security-center.com",
        "username": "analyst",
        "password": "analyst123", 
        "first_name": "Security",
        "last_name": "Analyst",
        "role": "security_analyst",
        "status": "active",
        "description": "Security analyst for threat analysis"
    },
    {
        "email": "user1@example.com",
        "username": "testuser1",
        "password": "user123",
        "first_name": "Test",
        "last_name": "User One",
        "role": "user",
        "status": "active",
        "description": "Regular user account for testing"
    },
    {
        "email": "user2@example.com",
        "username": "testuser2", 
        "password": "user123",
        "first_name": "Test",
        "last_name": "User Two",
        "role": "user",
        "status": "active",
        "description": "Second regular user account for testing"
    },
    {
        "email": "inactive@example.com",
        "username": "inactiveuser",
        "password": "inactive123",
        "first_name": "Inactive",
        "last_name": "User",
        "role": "user",
        "status": "inactive",
        "description": "Inactive user account for testing access control"
    }
]

def create_test_users():
    """Create test user accounts in the database"""
    
    print("🚀 Creating Test User Accounts for Intelligent Security Policy Center")
    print("=" * 70)
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return False
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        print("📊 Connected to database successfully!")
        
        created_count = 0
        updated_count = 0
        
        for user_data in TEST_USERS:
            # Check if user exists
            cursor.execute(
                "SELECT id, email, username FROM users WHERE email = ? OR username = ?",
                (user_data["email"], user_data["username"])
            )
            existing_user = cursor.fetchone()
            
            # Hash password
            hashed_password = hash_password(user_data["password"])
            
            if existing_user:
                # Update existing user
                cursor.execute("""
                    UPDATE users SET 
                        hashed_password = ?,
                        password_hash = ?,
                        first_name = ?,
                        last_name = ?,
                        role = ?,
                        status = ?,
                        is_active = ?,
                        is_verified = 1
                    WHERE email = ?
                """, (
                    hashed_password,
                    hashed_password,  # For compatibility
                    user_data["first_name"],
                    user_data["last_name"],
                    user_data["role"],
                    user_data["status"],
                    1 if user_data["status"] == "active" else 0,
                    user_data["email"]
                ))
                updated_count += 1
                print(f"🔄 Updated: {user_data['email']} ({user_data['role']})")
            else:
                # Create new user
                cursor.execute("""
                    INSERT INTO users (
                        email, username, hashed_password, password_hash,
                        first_name, last_name, role, status,
                        is_active, is_verified, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_data["email"],
                    user_data["username"],
                    hashed_password,
                    hashed_password,  # For compatibility
                    user_data["first_name"],
                    user_data["last_name"],
                    user_data["role"],
                    user_data["status"],
                    1 if user_data["status"] == "active" else 0,
                    1,  # is_verified
                    datetime.utcnow().isoformat()
                ))
                created_count += 1
                print(f"✅ Created: {user_data['email']} ({user_data['role']})")
        
        # Commit changes
        conn.commit()
        
        print(f"\n📊 Summary: {created_count} created, {updated_count} updated")
        
        # Display all test accounts
        print("\n" + "=" * 70)
        print("🔐 TEST ACCOUNT CREDENTIALS")
        print("=" * 70)
        
        for user_data in TEST_USERS:
            role_icon = {
                "super_admin": "👑",
                "admin": "🛡️", 
                "security_analyst": "🔍",
                "user": "👤"
            }.get(user_data["role"], "❓")
            
            status_icon = "✅" if user_data["status"] == "active" else "❌"
            
            print(f"\n{role_icon} {status_icon} {user_data['role'].upper()}")
            print(f"   📧 Email: {user_data['email']}")
            print(f"   👤 Username: {user_data['username']}")
            print(f"   🔑 Password: {user_data['password']}")
            print(f"   📊 Status: {user_data['status']}")
            print(f"   📝 Description: {user_data['description']}")
        
        print(f"\n🔒 ROLE PERMISSIONS:")
        print("👑 SUPER_ADMIN: Full system access, user management, system configuration")
        print("🛡️ ADMIN: User management, appeal processing, audit logs, security management")
        print("🔍 SECURITY_ANALYST: Advanced analysis, threat intelligence, reporting")
        print("👤 USER: Email analysis, appeal submission, personal dashboard")
        
        # Verify creation
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'active'")
        active_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role IN ('admin', 'super_admin')")
        admin_users = cursor.fetchone()[0]
        
        print(f"\n📊 DATABASE STATISTICS:")
        print(f"   Total Users: {total_users}")
        print(f"   Active Users: {active_users}")
        print(f"   Admin Users: {admin_users}")
        
        print("\n✅ All test user accounts have been successfully created/updated!")
        print("🚀 You can now test the system with these accounts.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating test users: {e}")
        return False
        
    finally:
        if 'conn' in locals():
            conn.close()

def verify_users():
    """Verify that all test users were created successfully"""
    
    print("\n🔍 Verifying Test User Accounts...")
    print("-" * 40)
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        for user_data in TEST_USERS:
            cursor.execute(
                "SELECT email, role, status FROM users WHERE email = ?",
                (user_data["email"],)
            )
            user = cursor.fetchone()
            
            if user:
                email, role, status = user
                print(f"✅ {email} - {role} - {status}")
            else:
                print(f"❌ {user_data['email']} - NOT FOUND")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error verifying users: {e}")

if __name__ == "__main__":
    success = create_test_users()
    
    if success:
        verify_users()
        print("\n🎉 Test user creation completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Test user creation failed!")
        sys.exit(1)
