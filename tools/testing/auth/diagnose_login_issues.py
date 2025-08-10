#!/usr/bin/env python3
"""
登录问题诊断工具
==================================================
全面诊断登录功能问题并提供解决方案
"""

import asyncio
import sqlite3
import hashlib
import requests
import json
from datetime import datetime
from pathlib import Path

def check_database_users():
    """检查数据库中的用户记录"""
    print("🔍 步骤1: 检查数据库用户记录")
    print("=" * 50)
    
    db_path = "backend/security_center.db"
    if not Path(db_path).exists():
        print("❌ 数据库文件不存在")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查询所有用户
        cursor.execute("SELECT id, email, username, password_hash, is_active, role FROM users")
        users = cursor.fetchall()
        
        print(f"📊 找到 {len(users)} 个用户:")
        for user in users:
            user_id, email, username, password_hash, is_active, role = user
            print(f"  👤 ID: {user_id}")
            print(f"     📧 Email: {email}")
            print(f"     👤 Username: {username}")
            print(f"     🔒 Password Hash: {password_hash[:20]}...")
            print(f"     ✅ Active: {bool(is_active)}")
            print(f"     🎭 Role: {role}")
            print()
        
        conn.close()
        return len(users) > 0
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")
        return False

def test_password_combinations():
    """测试不同的密码组合"""
    print("🔐 步骤2: 测试密码组合")
    print("=" * 50)
    
    # 可能的用户名和密码组合
    test_combinations = [
        ("admin@security-center.com", "admin123"),
        ("admin@security-center.com", "test_password_123"),
        ("admin", "admin123"),
        ("admin", "test_password_123"),
        ("test@example.com", "test_password_123"),
    ]
    
    base_url = "http://127.0.0.1:8000/api/v1"
    
    for username, password in test_combinations:
        print(f"🧪 测试: {username} / {password}")
        
        try:
            response = requests.post(
                f"{base_url}/auth/login",
                data={"username": username, "password": password},
                timeout=10
            )
            
            print(f"   状态码: {response.status_code}")
            if response.status_code == 200:
                print(f"   ✅ 登录成功!")
                result = response.json()
                print(f"   🎫 Token: {result.get('access_token', 'N/A')[:20]}...")
                return username, password, result.get('access_token')
            else:
                print(f"   ❌ 登录失败: {response.text}")
                
        except Exception as e:
            print(f"   ❌ 请求失败: {e}")
        
        print()
    
    return None, None, None

def test_backend_endpoints():
    """测试后端端点可用性"""
    print("🌐 步骤3: 测试后端端点")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8000"
    endpoints = [
        "/",
        "/docs",
        "/api/v1/auth/login",
        "/api/v1/health",
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            print(f"✅ {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"❌ {endpoint}: {e}")

def create_test_user():
    """创建测试用户"""
    print("👤 步骤4: 创建测试用户")
    print("=" * 50)
    
    db_path = "backend/security_center.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查是否已存在测试用户
        cursor.execute("SELECT id FROM users WHERE email = ?", ("test@security-center.com",))
        if cursor.fetchone():
            print("ℹ️ 测试用户已存在")
            conn.close()
            return
        
        # 创建密码哈希
        password = "test_password_123"
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # 插入测试用户
        cursor.execute("""
            INSERT INTO users (email, username, password_hash, first_name, last_name, 
                             role, status, is_active, is_verified, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "test@security-center.com",
            "test@security-center.com", 
            password_hash,
            "Test",
            "User",
            "user",
            "active",
            1,
            1,
            datetime.utcnow().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        print("✅ 测试用户创建成功:")
        print("   📧 Email: test@security-center.com")
        print("   🔒 Password: test_password_123")
        
    except Exception as e:
        print(f"❌ 创建测试用户失败: {e}")

def test_frontend_backend_communication():
    """测试前端-后端通信"""
    print("🔗 步骤5: 测试前端-后端通信")
    print("=" * 50)
    
    # 检查CORS设置
    try:
        response = requests.options(
            "http://127.0.0.1:8000/api/v1/auth/login",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        print(f"CORS预检请求: {response.status_code}")
        print(f"CORS头部: {dict(response.headers)}")
        
    except Exception as e:
        print(f"❌ CORS测试失败: {e}")

def main():
    """主函数"""
    print("🛡️ 智能安全中心 - 登录问题诊断")
    print(f"⏰ 诊断时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 步骤1: 检查数据库用户
    has_users = check_database_users()
    
    # 步骤2: 测试后端端点
    test_backend_endpoints()
    
    # 步骤3: 如果没有用户，创建测试用户
    if not has_users:
        create_test_user()
    
    # 步骤4: 测试密码组合
    username, password, token = test_password_combinations()
    
    # 步骤5: 测试前端-后端通信
    test_frontend_backend_communication()
    
    print("\n" + "=" * 60)
    print("📋 诊断结果:")
    
    if username and password and token:
        print("✅ 找到有效的登录凭据:")
        print(f"   👤 用户名: {username}")
        print(f"   🔒 密码: {password}")
        print("✅ 后端认证正常工作")
        print("💡 问题可能在前端登录表单或网络通信")
    else:
        print("❌ 没有找到有效的登录凭据")
        print("💡 需要重置用户密码或创建新用户")

if __name__ == "__main__":
    main()
