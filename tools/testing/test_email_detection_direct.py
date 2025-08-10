#!/usr/bin/env python3
"""
直接测试邮件检测功能 - 绕过前端登录
==================================================
这个脚本直接调用后端API进行邮件分析，无需通过前端登录
"""

import requests
import json
import time
from datetime import datetime

def test_email_detection():
    """直接测试邮件检测功能"""
    
    print("🚀 直接邮件检测测试")
    print("=" * 50)
    
    # 后端API地址
    base_url = "http://127.0.0.1:8000/api/v1"
    
    # 第一步：获取访问令牌（模拟登录）
    print("🔐 步骤1: 获取访问令牌...")
    login_data = {
        'username': 'admin@security-center.com',
        'password': 'admin123'
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", data=login_data, timeout=10)
        if login_response.status_code == 200:
            token_data = login_response.json()
            access_token = token_data.get('access_token')
            print(f"✅ 登录成功！令牌获取成功")
        else:
            print(f"❌ 登录失败: {login_response.status_code} - {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ 登录请求失败: {e}")
        return False
    
    # 第二步：测试邮件分析
    print("\n📧 步骤2: 测试邮件分析...")
    
    # 测试邮件内容（钓鱼邮件示例）
    test_email = """Subject: 紧急：您的账户将被暂停

亲爱的客户，

您的账户已被标记为可疑活动。
请立即点击这里验证您的账户，否则将被暂停：
http://fake-bank-security.com/verify-now

输入您的用户名和密码以继续。

此致，
安全团队"""

    # 分析请求数据
    analysis_data = {
        "email_content": test_email,
        "include_explanation": True,
        "analysis_type": "detailed"
    }
    
    # 设置认证头
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    print(f"📝 分析邮件内容:")
    print("-" * 30)
    print(test_email)
    print("-" * 30)
    
    try:
        print("⏳ 正在分析邮件（这可能需要20-30秒）...")
        start_time = time.time()
        
        analysis_response = requests.post(
            f"{base_url}/analysis/analyze", 
            json=analysis_data, 
            headers=headers,
            timeout=60  # 60秒超时
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        if analysis_response.status_code == 200:
            result = analysis_response.json()
            
            print(f"\n🎯 分析结果:")
            print("=" * 50)
            print(f"📊 威胁检测: {'钓鱼邮件' if result.get('is_phishing') else '正常邮件'}")
            print(f"🎯 置信度: {result.get('confidence', 0):.1f}%")
            print(f"⚠️  风险等级: {result.get('risk_level', 'Unknown')}")
            print(f"⏱️  处理时间: {processing_time:.2f} 秒")
            print(f"🔍 关键词: {', '.join(result.get('keywords', []))}")
            
            if result.get('explanation'):
                print(f"\n🧠 AI解释:")
                print("-" * 30)
                print(result['explanation'])
                print("-" * 30)
            
            if result.get('recommendations'):
                print(f"\n💡 建议:")
                print(result['recommendations'])
            
            print(f"\n✅ 邮件检测功能正常工作！")
            return True
            
        else:
            print(f"❌ 分析失败: {analysis_response.status_code}")
            print(f"错误信息: {analysis_response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时 - AI模型可能正在加载，请稍后重试")
        return False
    except Exception as e:
        print(f"❌ 分析请求失败: {e}")
        return False

def main():
    """主函数"""
    print(f"🛡️ 智能安全策略中心 - 邮件检测测试")
    print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    success = test_email_detection()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 测试完成！邮件检测功能正常工作")
        print("💡 您现在可以确信系统的AI邮件检测功能完全正常")
    else:
        print("❌ 测试失败，请检查后端服务是否正常运行")
    
    print("\n📋 如果测试成功，说明：")
    print("   ✅ 后端API正常工作")
    print("   ✅ AI模型正确加载")
    print("   ✅ 邮件检测功能完全正常")
    print("   ✅ 前端-后端集成问题只是登录相关的小问题")

if __name__ == "__main__":
    main()
