#!/usr/bin/env python3
"""
🎯 Llama-Phishsense-1B 钓鱼邮件检测系统 (双模型架构优化版本)

技术架构：
- 🔍 检测模型: Phishsense-1B (专业钓鱼检测) → TRUE/FALSE
- 🧠 解释模型: Llama-3.2-1B-Instruct (指令调优模型) → 详细分析

性能指标：
- 准确率: 97% (论文数据)
- 召回率: 100% (论文数据)
- 模型大小: 2.3GB (检测) + 2.5GB (解释)

新功能：
✨ 模型自我解释 - 基于指令调优生成专业分析
📊 双模型协作 - 专业检测 + 智能解释
🚀 本地部署 - 完全离线运行
🎯 聊天模板 - 使用结构化对话提升解释质量
⚡ 优化参数 - 550tokens输出长度，避免截断
"""

import torch
import os
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM,
    LlamaForCausalLM,
    LlamaConfig
)
from peft import PeftModel
from safetensors import safe_open

class PhishingDetector:
    def __init__(self, detection_model_path="./Llama-Phishsense-1B", explanation_model_path="./Llama-3.2-1B-Pure"):
        """
        初始化双模型钓鱼邮件检测器 (优化版本)
        
        参数：
        - detection_model_path: Phishsense-1B 检测模型路径
        - explanation_model_path: Llama-3.2-1B-Instruct 解释模型路径
        
        架构设计：
        🔍 检测链路: Phishsense-1B → TRUE/FALSE (专业化)
        🧠 解释链路: Llama-3.2-1B-Instruct → 详细分析 (指令调优)
        """
        print("🚀 初始化双模型钓鱼邮件检测系统...")
        print("📊 架构: 专业检测 + 智能解释 (Instruct优化版本)")
        
        self.detection_model_path = detection_model_path
        self.explanation_model_path = explanation_model_path
        
        # 检测模型组件
        self.detection_tokenizer = None
        self.detection_model = None
        
        # 解释模型组件  
        self.explanation_tokenizer = None
        self.explanation_model = None
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"📱 使用设备: {self.device}")

    def load_models(self):
        """
        加载双模型系统
        """
        print("\n" + "="*80)
        print("🔧 正在加载双模型系统...")
        print("="*80)
        
        # 加载检测模型
        self._load_detection_model()
        
        # 加载解释模型
        self._load_explanation_model()
        
        print("\n✅ 双模型系统加载完成！")
        print("🎯 检测模型: Phishsense-1B (专业钓鱼检测)")
        print("🧠 解释模型: Llama-3.2-1B-Instruct (智能分析生成)")
        print("🎯 新特性: 指令调优 + 聊天模板 = 更高质量解释")

    def _load_detection_model(self):
        """
        加载 Phishsense-1B 检测模型
        """
        print("\n🔍 【检测模型加载】")
        print("-" * 50)
        
        # === 第1步: 加载分词器 ===
        print("📝 加载 Phishsense-1B 分词器...")
        self.detection_tokenizer = AutoTokenizer.from_pretrained(
            self.detection_model_path,
            local_files_only=True
        )
        
        # === 第2步: 手动加载基础模型 ===
        print("🏗️ 手动构建基础模型...")
        config_path = os.path.join(self.detection_model_path, "config.json")
        config = LlamaConfig.from_pretrained(config_path, local_files_only=True)
        
        base_model = LlamaForCausalLM(config)
        
        # 加载权重
        model_file = os.path.join(self.detection_model_path, "model.safetensors")
        print(f"📂 加载模型权重: {model_file}")
        
        with safe_open(model_file, framework="pt", device="cpu") as f:
            state_dict = {}
            for key in f.keys():
                state_dict[key] = f.get_tensor(key)
        
        base_model.load_state_dict(state_dict, strict=False)
        
        # === 第3步: 加载LoRA适配器 ===
        print("🔧 加载 LoRA 适配器...")
        self.detection_model = PeftModel.from_pretrained(
            base_model, 
            self.detection_model_path,
            local_files_only=True
        )
        
        # === 第4步: 模型优化 ===
        if self.device == "cuda":
            self.detection_model = self.detection_model.to('cuda')
            print("   └── 检测模型: GPU加速已启用")
        
        print("✅ Phishsense-1B 检测模型加载完成")

    def _load_explanation_model(self):
        """
        加载 Llama-3.2-1B-Instruct 解释模型 (优化版本)
        """
        print("\n🧠 【解释模型加载】")
        print("-" * 50)
        
        print("📝 加载 Llama-3.2-1B-Instruct 分词器...")
        self.explanation_tokenizer = AutoTokenizer.from_pretrained(
            self.explanation_model_path,
            local_files_only=True
        )
        
        # === Instruct版本应该自带聊天模板 ===
        if self.explanation_tokenizer.chat_template is not None:
            print("✅ 检测到内置聊天模板")
        else:
            print("🔧 设置 Llama-3.2 Instruct 聊天模板...")
            # Llama-3.2-Instruct 标准模板
            self.explanation_tokenizer.chat_template = """{% for message in messages %}{% if message['role'] == 'system' %}{{ '<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n' + message['content'] + '<|eot_id|>' }}{% elif message['role'] == 'user' %}{{ '<|start_header_id|>user<|end_header_id|>\n\n' + message['content'] + '<|eot_id|>' }}{% elif message['role'] == 'assistant' %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' + message['content'] + '<|eot_id|>' }}{% endif %}{% endfor %}{% if add_generation_prompt %}{{ '<|start_header_id|>assistant<|end_header_id|>\n\n' }}{% endif %}"""
            print("   └── 聊天模板设置完成")
        
        print("🏗️ 加载 Llama-3.2-1B-Instruct 模型...")
        self.explanation_model = AutoModelForCausalLM.from_pretrained(
            self.explanation_model_path,
            local_files_only=True,
            torch_dtype=torch.bfloat16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None
        )
        
        if self.device == "cuda":
            print("   └── 解释模型: GPU加速已启用")
        else:
            self.explanation_model = self.explanation_model.to('cpu')
            print("   └── 解释模型: CPU模式")
        
        print("✅ Llama-3.2-1B-Instruct 解释模型加载完成")

    def predict_email(self, email_text):
        """
        使用 Phishsense-1B 检测邮件 (专业检测)
        
        技术细节:
        - 使用论文指定的简洁提示词
        - 生成参数: max_new_tokens=5, temperature=0.01
        - 输出解析: 提取 TRUE/FALSE
        
        参数:
        - email_text: 邮件内容文本
        
        返回:
        - "TRUE": 钓鱼邮件
        - "FALSE": 正常邮件
        """
        if self.detection_model is None or self.detection_tokenizer is None:
            raise ValueError("检测模型未加载，请先调用 load_models()")
        
        # === 构建论文指定的检测提示词 ===
        prompt = f"Classify the following text as phishing or not. Respond with 'TRUE' or 'FALSE':\n\n{email_text}\nAnswer:"
        
        # === 分词和设备迁移 ===
        inputs = self.detection_tokenizer(prompt, return_tensors="pt")
        if self.device == "cuda":
            inputs = {key: value.to('cuda') for key, value in inputs.items()}
        
        # === 模型推理 (论文参数) ===
        with torch.no_grad():
            output = self.detection_model.generate(
                **inputs,
                max_new_tokens=5,           # 论文参数
                temperature=0.01,           # 论文参数  
                do_sample=False,            # 论文参数
                pad_token_id=self.detection_tokenizer.eos_token_id,
                eos_token_id=self.detection_tokenizer.eos_token_id
            )
        
        # === 解析检测结果 ===
        response = self.detection_tokenizer.decode(output[0], skip_special_tokens=True)
        
        # 提取Answer:后的内容
        if "Answer:" in response:
            answer_part = response.split("Answer:")[-1].strip().upper()
            if "TRUE" in answer_part:
                return "TRUE"
            elif "FALSE" in answer_part:
                return "FALSE"
        
        # 兜底逻辑
        response_upper = response.upper()
        if "TRUE" in response_upper and "FALSE" not in response_upper:
            return "TRUE"
        elif "FALSE" in response_upper and "TRUE" not in response_upper:
            return "FALSE"
        else:
            return "FALSE"  # 默认为正常邮件

    def explain_prediction(self, email_text, prediction_result):
        """
        使用 Llama-3.2-1B-Instruct 生成专业判断解释 (优化版本)
        
        新特性:
        - 使用聊天模板构建对话
        - 更好的角色定义和指令遵循
        - 优化的生成参数设置
        - 结构化输出格式
        
        参数:
        - email_text: 原始邮件内容
        - prediction_result: 检测结果 (TRUE/FALSE)
        
        返回:
        - 详细的专业安全分析报告
        """
        if self.explanation_model is None or self.explanation_tokenizer is None:
            raise ValueError("解释模型未加载，请先调用 load_models()")
        
        # 转换结果为可读文本
        prediction_text = "Phishing Email" if prediction_result == "TRUE" else "Legitimate Email"
        
        # === 构建基于聊天模板的对话提示 (全英文版本) ===
        if prediction_result == "TRUE":
            # 钓鱼邮件分析
            system_message = "You are a top cybersecurity expert specializing in phishing email threat analysis. Provide professional, detailed security analysis to help users understand risks and take appropriate action."
            user_message = f"""Please analyze this email that was detected as phishing by AI and provide a professional security assessment:

**Email Content**: "{email_text}"
**AI Detection Result**: Phishing Email (High Risk)

Please provide analysis in the following structure:

**🚨 RISK INDICATORS**
List specific suspicious elements and warning signs

**🎯 ATTACK STRATEGY** 
Analyze the attacker's purpose and methods

**⚠️ POTENTIAL HARM**
Explain possible losses and risks

**🔒 SECURITY ADVICE**
Provide specific countermeasures and protection recommendations

Use professional but understandable language, highlighting key risk points."""
        
        else:
            # 正常邮件分析  
            system_message = "You are a professional cybersecurity consultant responsible for evaluating email security. Even if emails appear normal, provide balanced security advice."
            user_message = f"""Please analyze this email that was detected as legitimate by AI and provide a balanced security assessment:

**Email Content**: "{email_text}"
**AI Detection Result**: Legitimate Email (Safe)

Please provide analysis in the following structure:

**✅ LEGITIMACY INDICATORS**
Explain specific features that make this email appear normal

**🛡️ TRUST FACTORS**
Analyze why this email appears credible

**📝 SECURITY REMINDERS**
Security points to note even for normal emails

**💡 BEST PRACTICES**
General recommendations for daily email security

Maintain objective analysis, both confirming safety and reminding basic security awareness."""
        
        # === 构建对话消息格式 ===
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
        ]
        
        try:
            # === 使用聊天模板构建输入 ===
            prompt = self.explanation_tokenizer.apply_chat_template(
                messages, 
                tokenize=False, 
                add_generation_prompt=True
            )
            
            # 分词和设备迁移
            inputs = self.explanation_tokenizer(prompt, return_tensors="pt")
            if self.device == "cuda":
                inputs = {key: value.to('cuda') for key, value in inputs.items()}
            
            # === Instruct模型优化参数 (增强版本) ===
            with torch.no_grad():
                outputs = self.explanation_model.generate(
                    **inputs,
                    do_sample=True,           # 启用采样
                    max_new_tokens=550,      # 大幅增加输出长度，避免截断
                    temperature=0.75,        # 稍微提升创造性
                    top_p=0.9,              # 增加词汇多样性
                    top_k=50,               # 适度扩大词汇范围
                    repetition_penalty=1.15, # 更强地避免重复
                    pad_token_id=self.explanation_tokenizer.eos_token_id,
                    eos_token_id=self.explanation_tokenizer.eos_token_id
                )
            
            # === 解码和内容提取 ===
            full_response = self.explanation_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # 提取助手回复部分
            if "<|start_header_id|>assistant<|end_header_id|>" in full_response:
                assistant_start = full_response.rfind("<|start_header_id|>assistant<|end_header_id|>")
                analysis = full_response[assistant_start:].replace("<|start_header_id|>assistant<|end_header_id|>", "").strip()
            else:
                # 备用方法：查找分析标志 (英文版本)
                analysis_indicators = ["🚨 RISK INDICATORS", "✅ LEGITIMACY INDICATORS", "**🚨 RISK INDICATORS**", "**✅ LEGITIMACY INDICATORS**"]
                analysis = ""
                
                for indicator in analysis_indicators:
                    if indicator in full_response:
                        start_pos = full_response.find(indicator)
                        analysis = full_response[start_pos:].strip()
                        break
                
                # 最后的备用方法
                if not analysis and len(full_response) > 100:
                    # 取响应的后70%
                    start_pos = int(len(full_response) * 0.3)
                    analysis = full_response[start_pos:].strip()
            
            # 清理和格式化
            analysis = analysis.replace('\\n\\n\\n', '\\n\\n').strip()
            
            # 质量检查 (调整阈值以适应更长生成)
            if len(analysis) < 120:
                print("⚠️ 生成内容过短，使用备用解释")
                return self._generate_basic_explanation(email_text, prediction_result)
            
            # 检查结构化内容 (英文关键词)
            structure_indicators = ["RISK INDICATORS", "ATTACK STRATEGY", "POTENTIAL HARM", "SECURITY ADVICE", "LEGITIMACY INDICATORS", "TRUST FACTORS", "SECURITY REMINDERS", "BEST PRACTICES"]
            if not any(indicator in analysis for indicator in structure_indicators):
                print("⚠️ 内容结构不完整，使用备用解释")
                return self._generate_basic_explanation(email_text, prediction_result)
            
            # 专业格式化输出
            risk_emoji = "🚨" if prediction_result == "TRUE" else "✅"
            risk_level = "High Risk" if prediction_result == "TRUE" else "Safe"
            
            formatted_analysis = f"""## {risk_emoji} Email Security Analysis Report

**Detection Result**: {prediction_text}
**Risk Level**: {risk_level}
**Analysis Model**: Llama-3.2-1B-Instruct

---

{analysis}

---
💡 **Technical Note**: Generated by optimized Llama-3.2-1B-Instruct model using professional security analysis framework. Please consider actual circumstances when making decisions."""
            
            return formatted_analysis
            
        except Exception as e:
            print(f"⚠️ Llama-3.2-1B-Instruct 分析生成失败: {e}")
            return self._generate_basic_explanation(email_text, prediction_result)

    def _generate_basic_explanation(self, email_text, prediction_result):
        """
        生成基础解释 (后备方案 - 英文版本)
        """
        prediction_text = "Phishing Email" if prediction_result == "TRUE" else "Legitimate Email"
        
        if prediction_result == "TRUE":
            return f"""Based on AI security model analysis, this email has been identified as a {prediction_text}.

Main risk indicators may include:
- Suspicious sender information or domain
- Urgent or threatening language
- Requests for sensitive information
- Suspicious links or attachments
- Grammar errors or spelling mistakes

Recommendation: Please handle this email with caution, avoid clicking links or providing personal information."""
        else:
            return f"""Based on AI security model analysis, this email has been identified as a {prediction_text}.

Security indicators show:
- Sender information appears relatively trustworthy
- Content language is normal and natural
- No obvious phishing characteristics detected
- Links and attachments appear relatively safe

Note: Even for normal emails, it is recommended to maintain basic cybersecurity awareness."""

# === 测试函数 ===

def quick_test(detector):
    """快速测试 - 演示双模型协作"""
    print("\n" + "🎯" + "="*79)
    print("🚀 快速测试 - 双模型协作演示")
    print("🎯" + "="*79)
    
    # 多样化测试样本集
    test_samples = [
        # === 钓鱼邮件样本 ===
        {
            "content": "URGENT: Your account will be suspended! Click here immediately to verify: http://fake-bank.com/verify",
            "type": "钓鱼邮件",
            "category": "账户威胁型"
        },
        {
            "content": "Congratulations! You've won $1,000,000 in our exclusive lottery! Click to claim your prize now: http://scam-lottery.win/claim?id=12345",
            "type": "钓鱼邮件", 
            "category": "虚假奖励型"
        },
        {
            "content": "Your PayPal payment of $299.99 has been processed. If this wasn't you, please verify your account immediately: http://fake-paypal-security.com",
            "type": "钓鱼邮件",
            "category": "支付诈骗型"
        },
        {
            "content": "IT Security Alert: Your password will expire in 2 hours. Update it now to prevent account lockout: http://company-fake-login.net/update",
            "type": "钓鱼邮件",
            "category": "IT支持诈骗型"
        },
        {
            "content": "Amazon: Your package delivery failed. Redeliver now with updated address: http://fake-amazon-delivery.org/redeliver",
            "type": "钓鱼邮件",
            "category": "快递诈骗型"
        },
        {
            "content": "Netflix: Your subscription has been cancelled due to payment failure. Restore access: http://netflix-fake-billing.com/restore",
            "type": "钓鱼邮件",
            "category": "订阅诈骗型"
        },
        
        # === 正常邮件样本 ===
        {
            "content": "Dear colleague, please find the meeting notes attached. Best regards, John from HR.",
            "type": "正常邮件",
            "category": "工作沟通"
        },
        {
            "content": "Thank you for your order #ORD-2024-12345. Your items will be shipped within 2-3 business days. Track your order at our customer portal.",
            "type": "正常邮件",
            "category": "订单确认"
        },
        {
            "content": "Reminder: Your annual performance review is scheduled for January 15th at 3 PM in Conference Room B. Please prepare your self-assessment.",
            "type": "正常邮件",
            "category": "工作提醒"
        },
        {
            "content": "Weekly Newsletter: This week's tech highlights include new AI developments, security updates, and industry trends. Read more in our blog.",
            "type": "正常邮件",
            "category": "新闻订阅"
        },
        {
            "content": "Your banking statement for December 2024 is now available. You can view it in your online banking portal or mobile app.",
            "type": "正常邮件",
            "category": "银行通知"
        },
        {
            "content": "Hi! Hope you're doing well. Are you free for coffee this weekend? Let me know what works for your schedule. - Sarah",
            "type": "正常邮件",
            "category": "社交问候"
        }
    ]
    
    print(f"📊 测试样本总数: {len(test_samples)} (钓鱼邮件: {sum(1 for s in test_samples if s['type'] == '钓鱼邮件')}, 正常邮件: {sum(1 for s in test_samples if s['type'] == '正常邮件')})")
    print("🎯 覆盖场景: 账户威胁、虚假奖励、支付诈骗、IT诈骗、快递诈骗、订阅诈骗、工作沟通、订单确认等")
    
    correct_count = 0
    total_count = len(test_samples)
    
    for i, sample in enumerate(test_samples, 1):
        print(f"\n📧 测试样本 {i}/{total_count}: {sample['type']} ({sample['category']})")
        print(f"📄 内容: {sample['content'][:80]}{'...' if len(sample['content']) > 80 else ''}")
        print("-" * 80)
        
        # 第一步：检测
        result = detector.predict_email(sample['content'])
        result_text = "🚨 钓鱼邮件" if result == "TRUE" else "✅ 正常邮件"
        
        # 判断检测准确性
        is_correct = (sample['type'] == "钓鱼邮件" and result == "TRUE") or (sample['type'] == "正常邮件" and result == "FALSE")
        accuracy_icon = "✅" if is_correct else "❌"
        if is_correct:
            correct_count += 1
        
        print(f"🔍 Phishsense-1B 检测: {result_text} {accuracy_icon}")
        print(f"🎯 预期结果: {sample['type']}")
        
        # 第二步：解释 (显示前6个样本和所有错误预测的解释)
        show_explanation = i <= 6 or not is_correct
        
        if show_explanation:
            print(f"🧠 Llama-3.2-1B-Instruct 分析:")
            print("📊" + "-" * 78)
            try:
                explanation = detector.explain_prediction(sample['content'], result)
                print(explanation)
            except Exception as e:
                print(f"   ⚠️ 解释生成失败: {e}")
            print("📊" + "-" * 78)
        else:
            print("💡 (解释已省略，可在交互模式中查看完整分析)")
    
    # 显示总体测试结果
    accuracy = (correct_count / total_count) * 100
    print(f"\n" + "="*80)
    print(f"📈 测试结果统计")
    print(f"="*80)
    print(f"✅ 正确预测: {correct_count}/{total_count}")
    print(f"📊 准确率: {accuracy:.1f}%")
    print(f"📄 论文期望准确率: 97.0%")
    
    if accuracy >= 95:
        print("🎉 测试结果优秀，达到论文水准！")
    elif accuracy >= 85:
        print("👍 测试结果良好！")
    elif accuracy >= 75:
        print("⚠️ 测试结果一般，可能需要调优")
    else:
        print("❌ 测试结果较差，需要检查模型")
    
    print(f"="*80)

def interactive_test(detector):
    """交互测试 - 用户输入邮件内容"""
    print("\n" + "🎮" + "="*79)
    print("🎮 交互测试模式 - 请输入邮件内容")
    print("🎮" + "="*79)
    print("💡 提示: 输入 'quit' 或 'exit' 退出")
    
    while True:
        print("\n" + "-" * 80)
        user_email = input("📧 请输入邮件内容: ").strip()
        
        if user_email.lower() in ['quit', 'exit', '退出', 'q']:
            print("👋 感谢使用！")
            break
            
        if not user_email:
            print("⚠️ 邮件内容不能为空，请重新输入")
            continue
        
        print(f"\n🔍 正在分析邮件...")
        print("=" * 80)
        
        # 检测
        result = detector.predict_email(user_email)
        result_text = "🚨 钓鱼邮件" if result == "TRUE" else "✅ 正常邮件"
        confidence = "高风险" if result == "TRUE" else "安全"
        
        print(f"📊 检测结果: {result_text}")
        print(f"🎯 风险等级: {confidence}")
        
        # 询问是否需要解释
        explain_choice = input(f"\n🤔 是否需要查看详细分析？[y/n]: ").strip().lower()
        if explain_choice in ['y', 'yes', '是', '需要']:
            print(f"\n🧠 正在使用Llama-3.2-1B生成详细分析...")
            print("-" * 60)
            
            # 生成解释
            explanation = detector.explain_prediction(user_email, result)
            print(explanation)
            print("-" * 60)

def main():
    """
    主函数 - 双模型钓鱼邮件检测系统
    """
    print("="*80)
    print("🎯 Llama-Phishsense-1B 双模型钓鱼邮件检测系统")
    print("="*80)
    print("🔍 检测模型: Phishsense-1B (专业钓鱼检测)")
    print("🧠 解释模型: Llama-3.2-1B (智能分析生成)")
    print("⚡ 新功能: 模型协作 + 自我解释")
    print("="*80)
    
    # 初始化检测器
    detector = PhishingDetector()
    
    try:
        # 加载双模型
        detector.load_models()
        
        # 选择测试模式
        print(f"\n🎮 请选择测试模式:")
        print(f"1. 快速测试 (预设样本)")
        print(f"2. 交互测试 (输入邮件)")
        print(f"3. 退出程序")
        
        while True:
            choice = input(f"\n👉 请输入选择 [1-3]: ").strip()
            
            if choice == "1":
                quick_test(detector)
            elif choice == "2":
                interactive_test(detector)
            elif choice == "3":
                print(f"\n👋 程序结束，感谢使用双模型检测系统！")
                break
            else:
                print(f"⚠️ 无效选择，请输入 1-3")
                
    except Exception as e:
        print(f"\n❌ 系统错误: {e}")
        print(f"💡 请检查模型文件是否完整")

if __name__ == "__main__":
    main() 