#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('backend/security_center.db')
cursor = conn.cursor()

# 检查表
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
print('数据库表:', tables)

if tables:
    try:
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        print(f'用户数量: {count}')
    except Exception as e:
        print(f'查询用户失败: {e}')

conn.close()
