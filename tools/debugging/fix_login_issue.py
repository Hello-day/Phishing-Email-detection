#!/usr/bin/env python3
"""
Fix Login Issue - 修复登录问题
检查和更新用户密码，确保登录功能正常
"""

import sqlite3
import bcrypt
import requests
import json

DB_PATH = "backend/security_center.db"
API_BASE = "http://127.0.0.1:8000"

def hash_password(password: str) -> str:
    """使用bcrypt哈希密码"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except:
        return False

def fix_user_passwords():
    """修复所有用户的密码"""
    
    print("🔧 修复用户密码...")
    
    # 文档中的用户凭据
    users_credentials = [
        ("superadmin@security-center.com", "superadmin123"),
        ("admin@security-center.com", "admin123"),
        ("analyst@security-center.com", "analyst123"),
        ("user1@example.com", "user123"),
        ("user2@example.com", "user123"),
        ("inactiveuser@example.com", "inactive123")
    ]
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for email, password in users_credentials:
        # 生成新的密码哈希
        new_hash = hash_password(password)
        
        # 更新数据库
        cursor.execute("""
            UPDATE users SET 
                hashed_password = ?,
                is_verified = 1,
                is_active = CASE 
                    WHEN email = 'inactiveuser@example.com' THEN 0 
                    ELSE 1 
                END
            WHERE email = ?
        """, (new_hash, email))
        
        print(f"✅ 更新: {email}")
    
    conn.commit()
    conn.close()
    print("🎉 所有密码已更新!")

def test_password_verification():
    """测试密码验证"""
    
    print("\n🔍 测试密码验证...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    test_cases = [
        ("admin@security-center.com", "admin123"),
        ("superadmin@security-center.com", "superadmin123")
    ]
    
    for email, password in test_cases:
        cursor.execute("SELECT hashed_password FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()
        
        if result:
            hashed_pwd = result[0]
            is_valid = verify_password(password, hashed_pwd)
            status = "✅ 通过" if is_valid else "❌ 失败"
            print(f"  {email}: {status}")
        else:
            print(f"  {email}: ❌ 用户不存在")
    
    conn.close()

def test_login_api():
    """测试登录API"""
    
    print("\n🌐 测试登录API...")
    
    # 测试admin登录
    login_data = {
        "username": "admin@security-center.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/api/v1/auth/login",
            data=login_data,
            timeout=10
        )
        
        print(f"📡 API响应状态: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 登录成功!")
            print(f"🎟️ 获得Token: {result.get('access_token', 'N/A')[:20]}...")
        else:
            print(f"❌ 登录失败: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后端服务 (端口8000)")
    except Exception as e:
        print(f"❌ API测试错误: {e}")

def check_database_status():
    """检查数据库状态"""
    
    print("📊 检查数据库状态...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    cursor.execute("SELECT email, role, is_active, is_verified FROM users ORDER BY role")
    users = cursor.fetchall()
    
    print(f"\n📈 总用户数: {total_users}")
    print("\n👥 用户列表:")
    
    for user in users:
        email, role, is_active, is_verified = user
        active_icon = "🟢" if is_active else "🔴"
        verified_icon = "✅" if is_verified else "❌"
        print(f"  {active_icon}{verified_icon} {email} - {role}")
    
    conn.close()

if __name__ == "__main__":
    print("🚀 登录问题修复工具")
    print("=" * 50)
    
    # 1. 检查数据库状态
    check_database_status()
    
    # 2. 修复密码
    fix_user_passwords()
    
    # 3. 测试密码验证
    test_password_verification()
    
    # 4. 测试登录API
    test_login_api()
    
    print("\n🎯 修复完成! 现在尝试登录:")
    print("📧 admin@security-center.com")
    print("🔑 admin123") 