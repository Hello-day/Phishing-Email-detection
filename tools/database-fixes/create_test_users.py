#!/usr/bin/env python3
"""
Create Test User Accounts Script
Creates multiple test user accounts with different roles for testing
"""

import sys
import os
import asyncio
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# Add backend to path (adjusted for tools/database-fixes/ location)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from models.user import User, UserRole, UserStatus
from core.database import Base
from core.security import get_password_hash

# Database configuration
DATABASE_URL = "sqlite:///./backend/security_center.db"

# Test user accounts configuration
TEST_USERS = [
    {
        "email": "admin@security-center.com",
        "username": "admin",
        "password": "admin123",
        "first_name": "System",
        "last_name": "Administrator",
        "role": UserRole.ADMIN,
        "status": UserStatus.ACTIVE,
        "description": "Main system administrator account"
    },
    {
        "email": "superadmin@security-center.com", 
        "username": "superadmin",
        "password": "superadmin123",
        "first_name": "Super",
        "last_name": "Administrator",
        "role": UserRole.SUPER_ADMIN,
        "status": UserStatus.ACTIVE,
        "description": "Super administrator with full system access"
    },
    {
        "email": "analyst@security-center.com",
        "username": "analyst",
        "password": "analyst123", 
        "first_name": "Security",
        "last_name": "Analyst",
        "role": UserRole.SECURITY_ANALYST,
        "status": UserStatus.ACTIVE,
        "description": "Security analyst for threat analysis"
    },
    {
        "email": "user1@example.com",
        "username": "testuser1",
        "password": "user123",
        "first_name": "Test",
        "last_name": "User One",
        "role": UserRole.USER,
        "status": UserStatus.ACTIVE,
        "description": "Regular user account for testing"
    },
    {
        "email": "user2@example.com",
        "username": "testuser2", 
        "password": "user123",
        "first_name": "Test",
        "last_name": "User Two",
        "role": UserRole.USER,
        "status": UserStatus.ACTIVE,
        "description": "Second regular user account for testing"
    },
    {
        "email": "inactive@example.com",
        "username": "inactiveuser",
        "password": "inactive123",
        "first_name": "Inactive",
        "last_name": "User",
        "role": UserRole.USER,
        "status": UserStatus.INACTIVE,
        "description": "Inactive user account for testing access control"
    }
]

def create_test_users():
    """Create test user accounts in the database"""
    
    print("🚀 Creating Test User Accounts for Intelligent Security Policy Center")
    print("=" * 70)
    
    # Create database engine and session
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    session = SessionLocal()
    
    try:
        created_users = []
        updated_users = []
        
        for user_data in TEST_USERS:
            # Check if user already exists
            existing_user = session.query(User).filter(
                (User.email == user_data["email"]) | 
                (User.username == user_data["username"])
            ).first()
            
            if existing_user:
                # Update existing user
                existing_user.hashed_password = get_password_hash(user_data["password"])
                existing_user.first_name = user_data["first_name"]
                existing_user.last_name = user_data["last_name"]
                existing_user.role = user_data["role"]
                existing_user.status = user_data["status"]
                existing_user.is_active = user_data["status"] == UserStatus.ACTIVE
                existing_user.is_verified = True
                existing_user.updated_at = datetime.utcnow()
                
                updated_users.append({
                    "email": existing_user.email,
                    "username": existing_user.username,
                    "role": existing_user.role.value,
                    "status": existing_user.status.value
                })
                
                print(f"✅ Updated existing user: {user_data['email']} ({user_data['role'].value})")
            else:
                # Create new user
                new_user = User(
                    email=user_data["email"],
                    username=user_data["username"],
                    hashed_password=get_password_hash(user_data["password"]),
                    first_name=user_data["first_name"],
                    last_name=user_data["last_name"],
                    role=user_data["role"],
                    status=user_data["status"],
                    is_active=user_data["status"] == UserStatus.ACTIVE,
                    is_verified=True,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                
                session.add(new_user)
                
                created_users.append({
                    "email": user_data["email"],
                    "username": user_data["username"],
                    "password": user_data["password"],
                    "role": user_data["role"].value,
                    "status": user_data["status"].value,
                    "description": user_data["description"]
                })
                
                print(f"✅ Created new user: {user_data['email']} ({user_data['role'].value})")
        
        # Commit all changes
        session.commit()
        
        print("\n" + "=" * 70)
        print("📋 TEST USER ACCOUNTS SUMMARY")
        print("=" * 70)
        
        # Display all test accounts
        all_users = session.query(User).all()
        
        print(f"\n📊 Total Users in Database: {len(all_users)}")
        print(f"🆕 New Users Created: {len(created_users)}")
        print(f"🔄 Existing Users Updated: {len(updated_users)}")
        
        print("\n🔐 TEST ACCOUNT CREDENTIALS:")
        print("-" * 50)
        
        for user_data in TEST_USERS:
            role_icon = {
                UserRole.SUPER_ADMIN: "👑",
                UserRole.ADMIN: "🛡️", 
                UserRole.SECURITY_ANALYST: "🔍",
                UserRole.USER: "👤"
            }.get(user_data["role"], "❓")
            
            status_icon = "✅" if user_data["status"] == UserStatus.ACTIVE else "❌"
            
            print(f"{role_icon} {status_icon} {user_data['role'].value.upper()}")
            print(f"   Email: {user_data['email']}")
            print(f"   Username: {user_data['username']}")
            print(f"   Password: {user_data['password']}")
            print(f"   Status: {user_data['status'].value}")
            print(f"   Description: {user_data['description']}")
            print()
        
        print("🔒 ROLE PERMISSIONS:")
        print("-" * 30)
        print("👑 SUPER_ADMIN: Full system access, user management, system configuration")
        print("🛡️ ADMIN: User management, appeal processing, audit logs, security management")
        print("🔍 SECURITY_ANALYST: Advanced analysis, threat intelligence, reporting")
        print("👤 USER: Email analysis, appeal submission, personal dashboard")
        
        print("\n✅ All test user accounts have been successfully created/updated!")
        print("🚀 You can now test the system with these accounts.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating test users: {e}")
        session.rollback()
        return False
        
    finally:
        session.close()

def verify_users():
    """Verify that all test users were created successfully"""
    
    print("\n🔍 Verifying Test User Accounts...")
    print("-" * 40)
    
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        for user_data in TEST_USERS:
            user = session.query(User).filter(User.email == user_data["email"]).first()
            
            if user:
                print(f"✅ {user.email} - {user.role.value} - {user.status.value}")
            else:
                print(f"❌ {user_data['email']} - NOT FOUND")
        
        print(f"\n📊 Database Statistics:")
        total_users = session.query(User).count()
        active_users = session.query(User).filter(User.status == UserStatus.ACTIVE).count()
        admin_users = session.query(User).filter(User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN])).count()
        
        print(f"   Total Users: {total_users}")
        print(f"   Active Users: {active_users}")
        print(f"   Admin Users: {admin_users}")
        
    finally:
        session.close()

if __name__ == "__main__":
    success = create_test_users()
    
    if success:
        verify_users()
        print("\n🎉 Test user creation completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Test user creation failed!")
        sys.exit(1)
