#!/usr/bin/env python3
"""
Create Database and Test Users Script
Creates the database tables and test user accounts
"""

import sys
import os
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add backend to path (adjusted for tools/database-fixes/ location)
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from models.user import User, UserRole, UserStatus, Base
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

def create_database_and_users():
    """Create database tables and test user accounts"""
    
    print("🚀 Creating Database and Test User Accounts")
    print("=" * 60)
    
    # Create database engine
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    
    # Create all tables
    print("📊 Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        print("\n👥 Creating test user accounts...")
        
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
                existing_user.is_superuser = user_data["role"] == UserRole.SUPER_ADMIN
                existing_user.updated_at = datetime.utcnow()
                
                print(f"🔄 Updated: {user_data['email']} ({user_data['role'].value})")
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
                    is_superuser=user_data["role"] == UserRole.SUPER_ADMIN,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                
                session.add(new_user)
                print(f"✅ Created: {user_data['email']} ({user_data['role'].value})")
        
        # Commit all changes
        session.commit()
        
        print("\n" + "=" * 60)
        print("🔐 TEST ACCOUNT CREDENTIALS")
        print("=" * 60)
        
        for user_data in TEST_USERS:
            role_icon = {
                UserRole.SUPER_ADMIN: "👑",
                UserRole.ADMIN: "🛡️", 
                UserRole.SECURITY_ANALYST: "🔍",
                UserRole.USER: "👤"
            }.get(user_data["role"], "❓")
            
            status_icon = "✅" if user_data["status"] == UserStatus.ACTIVE else "❌"
            
            print(f"\n{role_icon} {status_icon} {user_data['role'].value.upper()}")
            print(f"   📧 Email: {user_data['email']}")
            print(f"   👤 Username: {user_data['username']}")
            print(f"   🔑 Password: {user_data['password']}")
            print(f"   📊 Status: {user_data['status'].value}")
            print(f"   📝 Description: {user_data['description']}")
        
        print(f"\n🔒 ROLE PERMISSIONS:")
        print("👑 SUPER_ADMIN: Full system access, user management, system configuration")
        print("🛡️ ADMIN: User management, appeal processing, audit logs, security management")
        print("🔍 SECURITY_ANALYST: Advanced analysis, threat intelligence, reporting")
        print("👤 USER: Email analysis, appeal submission, personal dashboard")
        
        # Verify creation
        print(f"\n📊 DATABASE STATISTICS:")
        total_users = session.query(User).count()
        active_users = session.query(User).filter(User.status == UserStatus.ACTIVE).count()
        admin_users = session.query(User).filter(User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN])).count()
        
        print(f"   Total Users: {total_users}")
        print(f"   Active Users: {active_users}")
        print(f"   Admin Users: {admin_users}")
        
        print("\n✅ Database and test users created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        session.rollback()
        return False
        
    finally:
        session.close()

if __name__ == "__main__":
    success = create_database_and_users()
    
    if success:
        print("\n🎉 Setup completed successfully!")
        print("🚀 You can now test the system with the created accounts.")
        sys.exit(0)
    else:
        print("\n❌ Setup failed!")
        sys.exit(1)
