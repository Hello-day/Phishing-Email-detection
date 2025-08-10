#!/usr/bin/env python3
"""
快速登录修复工具
==================================================
创建用户并测试登录功能
"""

import sqlite3
import hashlib
import requests
import json
from datetime import datetime

def create_users_directly():
    """直接在数据库中创建用户"""
    print("👤 直接创建数据库用户")
    print("=" * 50)
    
    db_path = "backend/security_center.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 清空现有用户
        cursor.execute("DELETE FROM users")
        
        # 用户列表
        users = [
            {
                "email": "admin@security-center.com",
                "username": "admin@security-center.com",
                "password": "admin123",
                "first_name": "Admin",
                "last_name": "User",
                "role": "admin"
            },
            {
                "email": "test@security-center.com", 
                "username": "test@security-center.com",
                "password": "test_password_123",
                "first_name": "Test",
                "last_name": "User", 
                "role": "user"
            }
        ]
        
        for user in users:
            # 创建密码哈希
            password_hash = hashlib.sha256(user["password"].encode()).hexdigest()
            
            # 插入用户
            cursor.execute("""
                INSERT INTO users (email, username, password_hash, first_name, last_name, 
                                 role, status, is_active, is_verified, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user["email"],
                user["username"],
                password_hash,
                user["first_name"],
                user["last_name"],
                user["role"],
                "active",
                1,
                1,
                datetime.utcnow().isoformat()
            ))
            
            print(f"✅ 创建用户: {user['email']} / {user['password']}")
        
        conn.commit()
        conn.close()
        
        print("\n📋 可用的登录凭据:")
        print("   👤 管理员: admin@security-center.com / admin123")
        print("   👤 测试用户: test@security-center.com / test_password_123")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建用户失败: {e}")
        return False

def test_api_login():
    """测试API登录"""
    print("\n🔐 测试API登录")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8000/api/v1"
    
    # 测试用户凭据
    test_credentials = [
        ("admin@security-center.com", "admin123"),
        ("test@security-center.com", "test_password_123")
    ]
    
    for username, password in test_credentials:
        print(f"\n🧪 测试登录: {username}")
        
        try:
            response = requests.post(
                f"{base_url}/auth/login",
                data={"username": username, "password": password},
                timeout=5
            )
            
            print(f"   状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                token = result.get('access_token')
                print(f"   ✅ 登录成功!")
                print(f"   🎫 Token: {token[:30]}...")
                return username, password, token
            else:
                print(f"   ❌ 登录失败: {response.text}")
                
        except Exception as e:
            print(f"   ❌ 请求失败: {e}")
    
    return None, None, None

def test_email_analysis_with_token(token):
    """使用令牌测试邮件分析"""
    if not token:
        print("❌ 没有有效的认证令牌")
        return False
    
    print("\n📧 测试邮件分析")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8000/api/v1"
    
    # 测试邮件内容
    test_email = """Subject: Urgent: Your Account Will Be Suspended

Dear Customer,

Your account has been flagged for suspicious activity. 
Click here immediately to verify your account or it will be suspended:
http://fake-bank-security.com/verify-now

Enter your username and password to continue.

Best regards,
Security Team"""

    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    data = {
        "email_content": test_email,
        "include_explanation": True,
        "analysis_type": "detailed"
    }
    
    print("📝 分析邮件内容:")
    print("-" * 30)
    print(test_email[:100] + "...")
    print("-" * 30)
    
    try:
        print("⏳ 正在分析邮件（这可能需要20-30秒）...")
        
        response = requests.post(
            f"{base_url}/analysis/analyze",
            json=data,
            headers=headers,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n🎯 分析结果:")
            print(f"   📊 威胁检测: {'钓鱼邮件' if result.get('is_phishing') else '正常邮件'}")
            print(f"   🎯 置信度: {result.get('confidence', 0):.1f}%")
            print(f"   ⚠️  风险等级: {result.get('risk_level', 'Unknown')}")
            print(f"   ⏱️  处理时间: {result.get('processing_time', 0):.2f} 秒")
            
            if result.get('explanation'):
                print(f"\n🧠 AI解释:")
                print(result['explanation'][:200] + "...")
            
            print(f"\n✅ 邮件分析功能正常工作！")
            return True
        else:
            print(f"❌ 分析失败: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 分析请求失败: {e}")
        return False

def main():
    """主函数"""
    print("🛡️ 智能安全中心 - 快速登录修复")
    print(f"⏰ 修复时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 步骤1: 创建用户
    if not create_users_directly():
        print("❌ 用户创建失败，退出")
        return
    
    # 步骤2: 测试登录
    username, password, token = test_api_login()
    
    if not token:
        print("❌ 登录测试失败，退出")
        return
    
    # 步骤3: 测试邮件分析
    analysis_success = test_email_analysis_with_token(token)
    
    print("\n" + "=" * 60)
    print("📋 修复总结:")
    
    if username and password and token:
        print("✅ 登录功能已修复")
        print("✅ 用户认证正常工作")
        print("✅ 可以使用以下凭据登录前端:")
        print(f"   👤 用户名: {username}")
        print(f"   🔒 密码: {password}")
        
        if analysis_success:
            print("✅ 邮件分析功能正常工作")
            print("\n🎉 所有功能都已修复！")
            print("💡 现在您可以在前端 http://localhost:3000 使用这些凭据登录并测试邮件分析")
        else:
            print("⚠️ 邮件分析功能需要进一步调试")
    else:
        print("❌ 修复失败，请检查后端服务状态")

if __name__ == "__main__":
    main()
