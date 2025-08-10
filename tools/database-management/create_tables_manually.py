#!/usr/bin/env python3
"""
手动创建数据库表和用户
"""

import sqlite3
import hashlib
from datetime import datetime

def create_tables():
    """手动创建数据库表"""
    print("🗄️ 手动创建数据库表")
    print("=" * 50)
    
    conn = sqlite3.connect('backend/security_center.db')
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email VARCHAR(255) UNIQUE NOT NULL,
            username VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            first_name VARCHAR(100),
            last_name VARCHAR(100),
            role VARCHAR(50) DEFAULT 'user',
            status VARCHAR(50) DEFAULT 'active',
            is_active BOOLEAN DEFAULT 1,
            is_verified BOOLEAN DEFAULT 0,
            department VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    # 创建其他必要的表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS email_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            email_content TEXT NOT NULL,
            is_phishing BOOLEAN NOT NULL,
            confidence_score REAL,
            threat_level VARCHAR(50),
            keywords TEXT,
            ai_explanation TEXT,
            analysis_duration_seconds REAL,
            email_subject VARCHAR(500),
            sender_domain VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS threat_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_type VARCHAR(50) NOT NULL,
            value VARCHAR(500) NOT NULL,
            description TEXT,
            severity VARCHAR(50) DEFAULT 'medium',
            is_active BOOLEAN DEFAULT 1,
            added_by INTEGER,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (added_by) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS whitelist_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_type VARCHAR(50) NOT NULL,
            value VARCHAR(500) NOT NULL,
            description TEXT,
            is_active BOOLEAN DEFAULT 1,
            added_by INTEGER,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (added_by) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    print("✅ 数据库表创建成功")
    
    return conn, cursor

def create_users(conn, cursor):
    """创建测试用户"""
    print("\n👤 创建测试用户")
    print("=" * 50)
    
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
        cursor.execute('''
            INSERT INTO users (email, username, password_hash, first_name, last_name, 
                             role, status, is_active, is_verified, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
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
    
    print("\n📋 可用的登录凭据:")
    print("   👤 管理员: admin@security-center.com / admin123")
    print("   👤 测试用户: test@security-center.com / test_password_123")

def main():
    """主函数"""
    print("🛡️ 智能安全中心 - 手动数据库初始化")
    print(f"⏰ 初始化时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        # 创建表
        conn, cursor = create_tables()
        
        # 创建用户
        create_users(conn, cursor)
        
        # 验证创建结果
        cursor.execute('SELECT COUNT(*) FROM users')
        user_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT email, role FROM users')
        users = cursor.fetchall()
        
        print(f"\n✅ 数据库初始化完成")
        print(f"📊 创建了 {user_count} 个用户:")
        for email, role in users:
            print(f"   - {email} ({role})")
        
        conn.close()
        
        print("\n🎉 现在可以测试登录功能了！")
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")

if __name__ == "__main__":
    main()
