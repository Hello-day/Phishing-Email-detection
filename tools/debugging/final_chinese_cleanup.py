#!/usr/bin/env python3
"""
Final Chinese Text Cleanup Script
Systematically removes all remaining Chinese characters from Vue.js components
"""

import os
import re
from typing import Dict, List

class FinalChineseCleanup:
    def __init__(self, frontend_dir: str = "src"):
        self.frontend_dir = frontend_dir
        self.chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
        
        # Comprehensive translation mappings
        self.translations = {
            # Mixed Chinese-English patterns
            '管理Threat域名、IPAddress和恶意发件人列表': 'Manage threat domains, IP addresses and malicious sender lists',
            '管理可信域名、IPAddress和发件人列表': 'Manage trusted domains, IP addresses and sender lists',
            '提交和管理您的邮件分析结果申诉': 'Submit and manage your email analysis result appeals',
            '管理您的个人信息和账户设置': 'Manage your personal information and account settings',
            '管理您的账户偏好设置和安全选项': 'Manage your account preferences and security options',
            '管理和监控AI模型性能、配置和版本': 'Manage and monitor AI model performance, configuration and versions',
            
            # Statistics and labels
            '威胁域名': 'Threat Domains',
            '恶意IP': 'Malicious IPs',
            '恶意邮箱': 'Malicious Emails',
            '今日拦截': 'Today Blocked',
            '可信域名': 'Trusted Domains',
            '可信IP': 'Trusted IPs',
            '可信邮箱': 'Trusted Emails',
            '今日通过': 'Today Allowed',
            
            # Search and filters
            '搜索域名、IP或邮箱...': 'Search domains, IPs or emails...',
            '所有类型': 'All Types',
            '域名': 'Domain',
            'IP地址': 'IP Address',
            '邮箱地址': 'Email Address',
            '所有状态': 'All Status',
            
            # Table headers
            '威胁项目': 'Threat Item',
            '可信项目': 'Trusted Item',
            '类型': 'Type',
            '威胁等级': 'Threat Level',
            '信任等级': 'Trust Level',
            '状态': 'Status',
            '添加时间': 'Added Time',
            '拦截次数': 'Block Count',
            '通过次数': 'Allow Count',
            '操作': 'Actions',
            
            # Buttons and actions
            '添加黑名单': 'Add to Blacklist',
            '添加白名单': 'Add to Whitelist',
            '批量导入': 'Bulk Import',
            '编辑': 'Edit',
            '停用': 'Disable',
            '启用': 'Enable',
            '删除': 'Delete',
            
            # Pagination
            '显示': 'Showing',
            '到': 'to',
            '条': 'items',
            '共': 'Total',
            '条记录': 'records',
            '上一页': 'Previous',
            '下一页': 'Next',
            
            # Appeals
            '我的申诉': 'My Appeals',
            '提交新申诉': 'Submit New Appeal',
            '提交申诉': 'Submit Appeal',
            '申诉类型': 'Appeal Type',
            '请选择申诉类型': 'Please select appeal type',
            '误报': 'False Positive',
            '正常邮件被标记为钓鱼邮件': 'Normal email marked as phishing',
            '漏报': 'False Negative',
            '钓鱼邮件未被检测': 'Phishing email not detected',
            '分析错误': 'Analysis Error',
            '分析结果有误': 'Analysis result is incorrect',
            '其他问题': 'Other Issues',
            '邮件内容或分析ID': 'Email Content or Analysis ID',
            '请粘贴相关邮件内容或提供分析ID': 'Please paste relevant email content or provide analysis ID',
            '申诉说明': 'Appeal Description',
            '请详细说明申诉原因和相关情况': 'Please describe the appeal reason and relevant circumstances in detail',
            '取消': 'Cancel',
            '提交中...': 'Submitting...',
            '申诉记录': 'Appeal Records',
            '暂无申诉记录': 'No appeal records',
            '申诉ID': 'Appeal ID',
            '提交时间': 'Submitted',
            '管理员回复': 'Administrator Reply',
            '回复时间': 'Reply Time',
            '撤销申诉': 'Withdraw Appeal',
            
            # Profile
            '用户资料': 'User Profile',
            '名字': 'First Name',
            '姓氏': 'Last Name',
            '邮箱地址': 'Email Address',
            '邮箱地址无法修改': 'Email address cannot be modified',
            '用户角色': 'User Role',
            '注册时间': 'Registration Time',
            '最后登录': 'Last Login',
            '重置': 'Reset',
            '更新中...': 'Updating...',
            '更新资料': 'Update Profile',
            
            # Settings
            '用户设置': 'User Settings',
            '常规设置': 'General Settings',
            '安全设置': 'Security Settings',
            '通知设置': 'Notification Settings',
            '界面语言': 'Interface Language',
            '简体中文': 'Simplified Chinese',
            '时区': 'Timezone',
            '北京时间': 'Beijing Time',
            '协调世界时': 'Coordinated Universal Time',
            '纽约时间': 'New York Time',
            '主题模式': 'Theme Mode',
            '浅色模式': 'Light Mode',
            '深色模式': 'Dark Mode',
            '跟随系统': 'Follow System',
            '修改密码': 'Change Password',
            '当前密码': 'Current Password',
            '新密码': 'New Password',
            '确认新密码': 'Confirm New Password',
            '修改中...': 'Changing...',
            '会话超时': 'Session Timeout',
            '自动登出时间（分钟）': 'Auto logout time (minutes)',
            '分钟': 'minutes',
            '小时': 'hour',
            '邮件通知': 'Email Notifications',
            '邮件分析结果通知': 'Email analysis result notifications',
            '安全警报通知': 'Security alert notifications',
            '系统更新通知': 'System update notifications',
            '保存中...': 'Saving...',
            '保存设置': 'Save Settings',
            
            # Audit logs
            '事件类型': 'Event Type',
            '登录': 'Login',
            '登出': 'Logout',
            '安全管理': 'Security Management',
            '系统配置': 'System Configuration',
            '用户': 'User',
            '时间': 'Time',
            '查看Details': 'View Details',
            
            # Model management
            'AI模型管理': 'AI Model Management',
            '系统状态': 'System Status',
            '正常运行': 'Running Normally',
            '平均响应时间': 'Average Response Time',
            '秒': 'seconds',
            '今日分析': 'Today Analysis',
            '次': 'times',
            '威胁检测模型': 'Threat Detection Model',
            '运行中': 'Running',
            '模型名称': 'Model Name',
            '版本': 'Version',
            '准确率': 'Accuracy',
            '内存使用': 'Memory Usage',
            'GPU使用率': 'GPU Usage',
            '最后更新': 'Last Updated',
            '配置': 'Configure',
            '查看日志': 'View Logs',
            '解释生成模型': 'Explanation Generation Model',
            '质量评分': 'Quality Score',
            '性能指标': 'Performance Metrics',
            '检测准确率': 'Detection Accuracy',
            '误报率': 'False Positive Rate',
            '平均处理时间': 'Average Processing Time',
            '系统可用性': 'System Availability',
            '模型配置': 'Model Configuration',
            '检测阈值': 'Detection Threshold',
            '当前': 'Current',
            '最大处理时间': 'Maximum Processing Time',
            '并发处理数': 'Concurrent Processing',
            '日志级别': 'Log Level',
            '重置配置': 'Reset Configuration',
            '保存配置': 'Save Configuration',
            '模型操作': 'Model Operations',
            '重启模型': 'Restart Model',
            '更新模型': 'Update Model',
            '运行诊断': 'Run Diagnostics',
            '导出指标': 'Export Metrics',
            
            # Status values
            '低': 'Low',
            '中': 'Medium',
            '高': 'High',
            '严重': 'Critical',
            '已验证': 'Verified',
            '待处理': 'Pending',
            '审核中': 'In Review',
            '已解决': 'Resolved',
            '已拒绝': 'Rejected',
            '成功': 'Success',
            '失败': 'Failed',
            '警告': 'Warning',
            '未知': 'Unknown',
            '从未': 'Never',
            
            # Messages
            '已停用': 'Disabled',
            '停用失败': 'Failed to disable',
            '已启用': 'Enabled',
            '启用失败': 'Failed to enable',
            '确定要删除': 'Are you sure you want to delete',
            '吗？': '?',
            '已删除': 'Deleted',
            '删除失败': 'Failed to delete',
            '批量导入功能开发中...': 'Bulk import feature under development...',
            '申诉提交成功！我们会尽快处理您的申诉。': 'Appeal submitted successfully! We will process your appeal as soon as possible.',
            '申诉提交失败，请重试': 'Appeal submission failed, please try again',
            '确定要撤销这个申诉吗？': 'Are you sure you want to withdraw this appeal?',
            '申诉已撤销': 'Appeal withdrawn',
            '撤销失败，请重试': 'Withdrawal failed, please try again',
            '资料更新成功！': 'Profile updated successfully!',
            '更新失败，请重试': 'Update failed, please try again',
            '设置保存成功！': 'Settings saved successfully!',
            '保存失败，请重试': 'Save failed, please try again',
            '新密码和确认密码不匹配': 'New password and confirm password do not match',
            '密码修改成功！': 'Password changed successfully!',
            '密码修改失败': 'Password change failed',
            '筛选条件已应用': 'Filter conditions applied',
            '筛选条件已Reset': 'Filter conditions reset',
            '日志Export功能开发Medium...': 'Log export feature under development...',
            '日志已Refresh': 'Logs refreshed',
            '详细信息': 'Details',
            '配置已保存': 'Configuration saved',
            '配置保存失败': 'Configuration save failed',
            '配置已重置为默认值': 'Configuration reset to default values',
            '确定要重启AI模型吗？这将暂时中断服务。': 'Are you sure you want to restart the AI model? This will temporarily interrupt service.',
            'AI模型重启中，请稍候...': 'AI model restarting, please wait...',
            '模型重启失败': 'Model restart failed',
            '模型更新功能开发中...': 'Model update feature under development...',
            '模型更新失败': 'Model update failed',
            '诊断测试运行中...': 'Diagnostic test running...',
            '诊断测试失败': 'Diagnostic test failed',
            '性能指标导出功能开发中...': 'Performance metrics export feature under development...',
        }
    
    def clean_file(self, file_path: str) -> bool:
        """Clean Chinese text from a single file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # Apply all translations
            for chinese, english in self.translations.items():
                content = content.replace(chinese, english)
            
            # Additional pattern-based replacements
            patterns = [
                # Complex mixed patterns
                (r'管理和监控AI模型性能、配置和版本', 'Manage and monitor AI model performance, configuration and versions'),
                (r'已知钓鱼网站域名', 'Known phishing website domain'),
                (r'恶意IP地址，多次发送钓鱼邮件', 'Malicious IP address, repeatedly sending phishing emails'),
                (r'诈骗邮箱地址', 'Fraudulent email address'),
                (r'这是一封来自银行的正常通知邮件，但被系统误判为钓鱼邮件。', 'This is a normal notification email from the bank, but was misidentified by the system as a phishing email.'),
                (r'经过审核，确认这是误报。我们已经更新了模型以避免类似问题。', 'After review, this is confirmed to be a false positive. We have updated the model to avoid similar issues.'),
                (r'分析结果显示的威胁类型与实际情况不符。', 'The threat type shown in the analysis results does not match the actual situation.'),
                (r'可信银行官方域名', 'Trusted bank official domain'),
                (r'内部邮件服务器IP', 'Internal email server IP'),
                (r'公司官方支持邮箱', 'Company official support email'),
                (r'Create User账户', 'Create User Account'),
                (r'成功Create User账户', 'Successfully created user account'),
                (r'邮件威胁分析', 'Email Threat Analysis'),
                (r'分析邮件并检测到High风险威胁', 'Analyzed email and detected high risk threat'),
                (r'登录尝试', 'Login Attempt'),
                (r'登录失败: Username或Password错误', 'Login failed: Username or password incorrect'),
                (r'更新黑名单', 'Update Blacklist'),
                (r'添加恶意Domain到黑名单', 'Added malicious domain to blacklist'),
                (r'Search用户...', 'Search users...'),
                (r'Export日志', 'Export Logs'),
                (r'查看Details', 'View Details'),
                (r'Showing.*?到', 'Showing \\1 to'),
                (r'检测.*?解释.*?模型配置功能开发中', 'Detection/explanation model configuration feature under development'),
                (r'检测.*?解释.*?模型日志查看功能开发中', 'Detection/explanation model log viewing feature under development'),
                
                # Number patterns
                (r'(\d+)天前', r'\\1 days ago'),
                (r'(\d+)小时前', r'\\1 hours ago'),
                (r'(\d+)分钟前', r'\\1 minutes ago'),
                (r'(\d+)秒前', r'\\1 seconds ago'),
                (r'(\d+)次', r'\\1 times'),
                (r'(\d+)条', r'\\1 items'),
                (r'第(\d+)页', r'Page \\1'),
                (r'共(\d+)页', r'Total \\1 pages'),
                (r'(\d+)秒', r'\\1 seconds'),
                (r'(\d+)分钟', r'\\1 minutes'),
                (r'(\d+)小时', r'\\1 hours'),
            ]
            
            for pattern, replacement in patterns:
                content = re.sub(pattern, replacement, content)
            
            # Write back if changes were made
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return True
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
        
        return False
    
    def clean_all_files(self) -> None:
        """Clean all Vue, TypeScript, and JavaScript files"""
        files_processed = 0
        files_updated = 0
        
        for root, dirs, files in os.walk(self.frontend_dir):
            for file in files:
                if file.endswith(('.vue', '.ts', '.js')):
                    file_path = os.path.join(root, file)
                    files_processed += 1
                    
                    if self.clean_file(file_path):
                        files_updated += 1
                        relative_path = os.path.relpath(file_path, self.frontend_dir)
                        print(f"✅ Updated: {relative_path}")
        
        print(f"\n🎉 Cleanup complete!")
        print(f"📁 Files processed: {files_processed}")
        print(f"🔧 Files updated: {files_updated}")

def main():
    print("🧹 Final Chinese Text Cleanup")
    print("=" * 50)
    
    cleaner = FinalChineseCleanup()
    cleaner.clean_all_files()
    
    print("\n🔍 Verifying cleanup...")
    # Re-scan to verify
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    remaining_chinese = []
    
    for root, dirs, files in os.walk("src"):
        for file in files:
            if file.endswith(('.vue', '.ts', '.js')):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    matches = chinese_pattern.findall(content)
                    if matches:
                        remaining_chinese.append((file_path, matches))
                except:
                    pass
    
    if remaining_chinese:
        print(f"⚠️ {len(remaining_chinese)} files still contain Chinese text:")
        for file_path, matches in remaining_chinese:
            print(f"  - {file_path}: {matches[:5]}...")  # Show first 5 matches
    else:
        print("✅ All Chinese text successfully removed!")

if __name__ == "__main__":
    main()
