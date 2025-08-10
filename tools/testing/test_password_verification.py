#!/usr/bin/env python3
"""
Test Password Verification
Check if password hashing and verification is working correctly
"""

import sqlite3
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.core.security import SecurityUtils

def test_password_verification():
    """Test password verification against database"""
    
    print("🔍 Testing Password Verification")
    print("=" * 50)
    
    # Connect to database
    db_path = "backend/security_center.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get user data
    cursor.execute("SELECT email, hashed_password FROM users WHERE email = ?", ("admin@security-center.com",))
    user_data = cursor.fetchone()
    
    if not user_data:
        print("❌ Admin user not found in database")
        return False
    
    email, stored_hash = user_data
    print(f"📧 Testing user: {email}")
    print(f"🔐 Stored hash: {stored_hash[:50]}...")
    
    # Test password verification
    test_password = "admin123"
    print(f"🔑 Testing password: {test_password}")
    
    try:
        is_valid = SecurityUtils.verify_password(test_password, stored_hash)
        print(f"✅ Password verification result: {is_valid}")
        
        if is_valid:
            print("🎉 Password verification successful!")
        else:
            print("❌ Password verification failed!")
            
            # Test creating a new hash
            new_hash = SecurityUtils.get_password_hash(test_password)
            print(f"🔄 New hash: {new_hash[:50]}...")
            
            # Test verification with new hash
            is_new_valid = SecurityUtils.verify_password(test_password, new_hash)
            print(f"🔄 New hash verification: {is_new_valid}")
            
    except Exception as e:
        print(f"❌ Error during password verification: {e}")
        return False
    
    conn.close()
    return is_valid

if __name__ == "__main__":
    test_password_verification()
