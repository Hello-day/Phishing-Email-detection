#!/usr/bin/env python3
"""
Debug Database Script
Check database structure and user accounts
"""

import sqlite3
import os

def check_database():
    """Check database structure and content"""
    
    db_path = "backend/security_center.db"
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return False
    
    print(f"✅ Database file found: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if users table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        table_exists = cursor.fetchone()
        print(f"Users table exists: {table_exists is not None}")
        
        if table_exists:
            # Get table structure
            cursor.execute("PRAGMA table_info(users)")
            columns = cursor.fetchall()
            print("\n📋 Users table structure:")
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
            
            # Count users
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]
            print(f"\n👥 Total users: {count}")
            
            if count > 0:
                # Show users
                cursor.execute("SELECT id, email, username, role, is_active, is_verified, hashed_password FROM users")
                users = cursor.fetchall()
                print("\n📊 User accounts:")
                print("ID | Email | Username | Role | Active | Verified | HasPassword")
                print("-" * 80)
                for user in users:
                    has_password = "Yes" if user[6] else "No"
                    print(f"{user[0]} | {user[1]} | {user[2]} | {user[3]} | {user[4]} | {user[5]} | {has_password}")
            else:
                print("⚠️ No users found in database")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Database Debug Check")
    print("=" * 50)
    check_database()
