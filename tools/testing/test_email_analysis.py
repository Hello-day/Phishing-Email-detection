#!/usr/bin/env python3
"""
测试邮件分析API功能
"""

import requests
import json
import time

# 测试邮件内容
test_emails = [
    {
        "name": "正常邮件",
        "content": "Dear customer, thank you for your business. Please visit our website for more information about our services."
    },
    {
        "name": "钓鱼邮件",
        "content": "URGENT: Your account has been suspended! Click here immediately to verify: http://fake-bank.com/verify or your account will be deleted within 24 hours!"
    }
]

def get_auth_token():
    """获取认证token"""
    base_url = "http://127.0.0.1:8001/api/v1"
    
    # 测试用户信息
    test_user = {
        "username": "test_user",
        "email": "test@example.com", 
        "password": "test_password_123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    print("🔐 尝试用户认证...")
    
    # 尝试登录 - OAuth2PasswordRequestForm需要username字段，但可以是email或username
    login_data = {
        "username": test_user["email"],  # 尝试用email登录
        "password": test_user["password"]
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", data=login_data)
        print(f"📊 登录状态码: {login_response.status_code}")
        print(f"📝 登录响应: {login_response.text}")
        if login_response.status_code == 200:
            token_data = login_response.json()
            print("✅ 登录成功")
            return token_data["access_token"]
    except Exception as e:
        print(f"❌ 登录失败: {e}")
    
    # 如果登录失败，尝试注册
    print("📝 尝试注册新用户...")
    try:
        register_response = requests.post(f"{base_url}/auth/register", json=test_user)
        if register_response.status_code in [200, 201]:
            print("✅ 注册成功，尝试登录...")
            login_response = requests.post(f"{base_url}/auth/login", data=login_data)
            if login_response.status_code == 200:
                token_data = login_response.json()
                print("✅ 登录成功")
                return token_data["access_token"]
        else:
            print(f"❌ 注册失败: {register_response.text}")
    except Exception as e:
        print(f"❌ 注册失败: {e}")
    
    return None

def test_email_analysis(auth_token):
    """测试邮件分析功能"""
    base_url = "http://127.0.0.1:8001/api/v1"
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    print("\n🧪 开始测试邮件分析功能...\n")
    
    for i, email in enumerate(test_emails, 1):
        print(f"📧 测试 {i}: {email['name']}")
        print(f"内容: {email['content'][:50]}...")
        
        # 准备请求数据
        data = {
            "email_content": email["content"],
            "include_explanation": True,
            "explanation_type": "detailed",
            "store_result": False
        }
        
        try:
            # 发送分析请求
            start_time = time.time()
            response = requests.post(f"{base_url}/analysis/analyze", json=data, headers=headers)
            end_time = time.time()
            
            print(f"⏱️  请求耗时: {end_time - start_time:.2f}秒")
            print(f"📊 状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"🎯 分析结果:")
                print(f"   - 是否钓鱼邮件: {'✅ 是' if result.get('is_phishing') else '❌ 否'}")
                print(f"   - 置信度: {result.get('confidence', 0):.2%}")
                print(f"   - 威胁等级: {result.get('threat_level', 'N/A')}")
                print(f"   - 风险等级: {result.get('risk_level', 'N/A')}")
                print(f"   - 处理时间: {result.get('processing_time', 0):.3f}秒")
                
                if result.get('keywords'):
                    print(f"   - 关键词: {', '.join(result['keywords'])}")
                
                if result.get('explanation'):
                    print(f"   - AI解释: {result['explanation'][:100]}...")
                
                print("✅ 分析成功!")
            else:
                print(f"❌ 分析失败: {response.text}")
                
        except Exception as e:
            print(f"❌ 请求失败: {e}")
        
        print("-" * 60)

def test_system_status(auth_token):
    """测试系统状态"""
    print("\n🔍 测试系统状态...")
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    try:
        response = requests.get("http://127.0.0.1:8001/api/v1/analysis/status", headers=headers)
        print(f"📊 状态码: {response.status_code}")
        
        if response.status_code == 200:
            status = response.json()
            print(f"🤖 AI模型可用: {'✅ 是' if status.get('ai_models_available') else '❌ 否'}")
            print(f"📈 系统状态: {json.dumps(status, indent=2, ensure_ascii=False)}")
        else:
            print(f"❌ 获取状态失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")

if __name__ == "__main__":
    print("🚀 智能安全策略中心 - 邮件分析API测试")
    print("=" * 60)
    
    # 测试健康检查
    try:
        health_response = requests.get("http://127.0.0.1:8001/health")
        if health_response.status_code == 200:
            print("✅ 后端服务健康")
        else:
            print("❌ 后端服务异常")
            exit(1)
    except:
        print("❌ 无法连接到后端服务")
        exit(1)
    
    # 获取认证token
    token = get_auth_token()
    if not token:
        print("❌ 无法获取认证token，测试终止")
        exit(1)
    
    # 运行测试
    test_email_analysis(token)
    test_system_status(token)
    
    print("\n🎯 测试完成!") 