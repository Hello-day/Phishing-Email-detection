#!/usr/bin/env python3
"""
简单的登录测试
"""

import requests

def test_login():
    # 测试登录
    login_data = {
        'username': 'test@example.com',
        'password': 'test_password_123'
    }
    
    print("🔐 测试用户登录...")
    
    try:
        response = requests.post('http://127.0.0.1:8001/api/v1/auth/login', data=login_data)
        print(f"📊 状态码: {response.status_code}")
        print(f"📝 响应: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            token = result.get('access_token', 'No token')
            print(f"✅ 登录成功! Token: {token[:50]}...")
            return token
        else:
            print("❌ 登录失败")
            return None
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_email_analysis_with_token(token):
    """测试带token的邮件分析"""
    if not token:
        print("❌ 没有有效token，跳过邮件分析测试")
        return
    
    print("\n🧪 测试邮件分析...")
    
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "email_content": "URGENT: Your account has been suspended! Click here to verify: http://fake-bank.com/verify",
        "include_explanation": True,
        "explanation_type": "detailed",
        "store_result": False
    }
    
    try:
        response = requests.post('http://127.0.0.1:8001/api/v1/analysis/analyze', json=data, headers=headers)
        print(f"📊 状态码: {response.status_code}")
        print(f"📝 响应: {response.text[:500]}...")
        
        if response.status_code == 200:
            result = response.json()
            print(f"🎯 分析结果:")
            print(f"   - 是否钓鱼: {result.get('is_phishing')}")
            print(f"   - 置信度: {result.get('confidence')}")
            print(f"   - 威胁等级: {result.get('threat_level')}")
            print("✅ 邮件分析成功!")
        else:
            print("❌ 邮件分析失败")
            
    except Exception as e:
        print(f"❌ 分析请求失败: {e}")

if __name__ == "__main__":
    print("🚀 简单登录和分析测试")
    print("=" * 50)
    
    # 测试登录
    token = test_login()
    
    # 测试邮件分析
    test_email_analysis_with_token(token)
    
    print("\n🎯 测试完成!") 