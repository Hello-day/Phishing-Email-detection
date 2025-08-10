#!/usr/bin/env python3
"""
检查数据库中的用户数据
"""

import asyncio
import sqlite3
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def check_user_data():
    """检查SQLite数据库中的用户数据"""
    print("🔍 检查数据库中的用户数据...")
    
    try:
        # 连接SQLite数据库
        conn = sqlite3.connect('./security_center.db')
        cursor = conn.cursor()
        
        # 查询所有用户
        cursor.execute("SELECT id, email, username, hashed_password, is_active, is_verified, role FROM users")
        users = cursor.fetchall()
        
        print(f"📊 找到 {len(users)} 个用户:")
        
        for user in users:
            user_id, email, username, hashed_password, is_active, is_verified, role = user
            print(f"\n👤 用户 {user_id}:")
            print(f"   📧 邮箱: {email}")
            print(f"   👤 用户名: {username}")
            print(f"   🔒 密码哈希: {hashed_password[:50]}...")
            print(f"   ✅ 激活状态: {bool(is_active)}")
            print(f"   ✅ 验证状态: {bool(is_verified)}")
            print(f"   👑 角色: {role}")
            
            # 测试密码验证
            test_password = "test_password_123"
            password_match = pwd_context.verify(test_password, hashed_password)
            print(f"   🔑 密码匹配测试 ('{test_password}'): {password_match}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库查询失败: {e}")

def test_password_hashing():
    """测试密码哈希功能"""
    print("\n🔐 测试密码哈希功能...")
    
    test_password = "test_password_123"
    
    # 生成哈希
    hashed = pwd_context.hash(test_password)
    print(f"📝 原密码: {test_password}")
    print(f"🔒 哈希结果: {hashed}")
    
    # 验证哈希
    verified = pwd_context.verify(test_password, hashed)
    print(f"✅ 验证结果: {verified}")

if __name__ == "__main__":
    print("🚀 数据库用户数据检查")
    print("=" * 50)
    
    # 检查用户数据
    asyncio.run(check_user_data())
    
    # 测试密码哈希
    test_password_hashing()
    
    print("\n🎯 检查完成!") 