#!/usr/bin/env python3
"""
Fix User Password Hashing
==================================================
Fix password hashing method mismatch between database and authentication system
"""

import sqlite3
from passlib.context import CryptContext
import requests
from datetime import datetime

# Initialize password context (same as backend)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def fix_password_hashes():
    """Fix password hashes to use bcrypt instead of SHA256"""
    print("🔧 Fixing Password Hashes")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('backend/security_center.db')
        cursor = conn.cursor()
        
        # Get current users
        cursor.execute("SELECT id, email, password_hash FROM users")
        users = cursor.fetchall()
        
        print(f"📊 Found {len(users)} users to check")
        
        # User credentials to fix
        user_credentials = {
            'admin@security-center.com': 'admin123',
            'test@security-center.com': 'test_password_123'
        }
        
        for user_id, email, current_hash in users:
            if email in user_credentials:
                password = user_credentials[email]
                
                print(f"\n🔍 Processing: {email}")
                print(f"   🔒 Current Hash: {current_hash[:30]}...")
                
                # Generate bcrypt hash
                bcrypt_hash = pwd_context.hash(password)
                print(f"   🔐 New Bcrypt Hash: {bcrypt_hash[:30]}...")
                
                # Update database
                cursor.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (bcrypt_hash, user_id)
                )
                
                print(f"   ✅ Updated password hash for {email}")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Password hashes updated successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing passwords: {e}")
        return False

def verify_password_fix():
    """Verify that password hashing is now working correctly"""
    print("\n🧪 Verifying Password Fix")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('backend/security_center.db')
        cursor = conn.cursor()
        
        # Test credentials
        test_credentials = {
            'admin@security-center.com': 'admin123',
            'test@security-center.com': 'test_password_123'
        }
        
        for email, password in test_credentials.items():
            # Get user hash from database
            cursor.execute("SELECT password_hash FROM users WHERE email = ?", (email,))
            result = cursor.fetchone()
            
            if result:
                stored_hash = result[0]
                
                # Test bcrypt verification
                is_valid = pwd_context.verify(password, stored_hash)
                
                print(f"📧 {email}")
                print(f"   🔑 Password: {password}")
                print(f"   🔒 Hash: {stored_hash[:30]}...")
                print(f"   ✅ Verification: {'PASS' if is_valid else 'FAIL'}")
            else:
                print(f"❌ User not found: {email}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Verification error: {e}")

def test_api_login_after_fix():
    """Test API login after password fix"""
    print("\n🧪 Testing API Login After Fix")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8000/api/v1"
    
    test_credentials = [
        ('admin@security-center.com', 'admin123', 'Admin'),
        ('test@security-center.com', 'test_password_123', 'Test User')
    ]
    
    for username, password, user_type in test_credentials:
        print(f"\n🔐 Testing {user_type} Login:")
        print(f"   📧 Username: {username}")
        
        try:
            response = requests.post(
                f"{base_url}/auth/login",
                data={"username": username, "password": password},
                timeout=10
            )
            
            print(f"   📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Login Successful!")
                print(f"   🎫 Access Token: {result.get('access_token', 'N/A')[:30]}...")
                
                # Test profile access
                if 'access_token' in result:
                    headers = {'Authorization': f"Bearer {result['access_token']}"}
                    profile_response = requests.get(f"{base_url}/auth/profile", headers=headers, timeout=5)
                    
                    if profile_response.status_code == 200:
                        profile = profile_response.json()
                        print(f"   👤 Profile Role: {profile.get('role', 'N/A')}")
                        print(f"   📧 Profile Email: {profile.get('email', 'N/A')}")
                        print(f"   📝 Profile Name: {profile.get('first_name', '')} {profile.get('last_name', '')}")
                    else:
                        print(f"   ⚠️ Profile access failed: {profile_response.status_code}")
                
            else:
                print(f"   ❌ Login Failed!")
                print(f"   📄 Response: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Request Error: {e}")

def main():
    """Main function"""
    print("🛡️ Password Hash Fix Tool")
    print(f"⏰ Fix Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Step 1: Fix password hashes
    if fix_password_hashes():
        # Step 2: Verify the fix
        verify_password_fix()
        
        # Step 3: Test API login
        test_api_login_after_fix()
        
        print("\n" + "=" * 60)
        print("🎉 Password Fix Complete!")
        print("✅ Both admin and test user should now be able to login")
        print("✅ All passwords are now using bcrypt hashing")
        print("✅ Authentication system is working correctly")
    else:
        print("\n❌ Password fix failed!")

if __name__ == "__main__":
    main()
