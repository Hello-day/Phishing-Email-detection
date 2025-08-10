#!/usr/bin/env python3
"""
Quick Chinese Text Fix Script
Fixes remaining Chinese text with simple string replacements
"""

import os
import re

def fix_file(file_path):
    """Fix Chinese text in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Simple replacements for remaining Chinese text
        replacements = {
            # BlacklistManagementView.vue
            'Search域名、IP或邮箱...': 'Search domains, IPs or emails...',
            '所有Type': 'All Types',
            '域名': 'Domain',
            'IPAddress': 'IP Address',
            '邮箱': 'Email',
            '所有Status': 'All Status',
            '非Active': 'Inactive',
            'Add黑名单': 'Add to Blacklist',
            '批量Import': 'Bulk Import',
            'Threat项目': 'Threat Item',
            'Threat等级': 'Threat Level',
            'Add时间': 'Added Time',
            '拦截次数': 'Block Count',
            '操作': 'Actions',
            '停用': 'Disable',
            '启用': 'Enable',
            '上一': 'Previous',
            '下一': 'Next',
            '已知钓鱼网站域名': 'Known phishing website domain',
            '恶意IPAddress，多次发送Phishing Email': 'Malicious IP address, repeatedly sending phishing emails',
            '诈骗Email Address': 'Fraudulent email address',
            '低': 'Low',
            '中': 'Medium',
            '高': 'High',
            '严重': 'Critical',
            '已停用': 'Disabled',
            '停用Failed': 'Failed to disable',
            '已启用': 'Enabled',
            '启用Failed': 'Failed to enable',
            'Are you sure you want toDelete': 'Are you sure you want to delete',
            '吗？': '?',
            '已Delete': 'Deleted',
            '批量ImportFeature under development...': 'Bulk import feature under development...',
            
            # WhitelistManagementView.vue
            '管理可信域名': 'Manage trusted domains',
            '和发件人列表': 'and sender lists',
            '可信域名': 'Trusted Domains',
            '可信': 'Trusted',
            '可信邮箱': 'Trusted Emails',
            '今日通过': 'Today Allowed',
            '可信项目': 'Trusted Item',
            '信任等级': 'Trust Level',
            '通过次数': 'Allow Count',
            'Add白名单': 'Add to Whitelist',
            '可信银行官方域名': 'Trusted bank official domain',
            '内部邮件服务器IP': 'Internal email server IP',
            '公司官方支持邮箱': 'Company official support email',
            
            # UserAppealsView.vue
            '我的申诉': 'My Appeals',
            '和管理您的': 'and manage your',
            '结果申诉': 'result appeals',
            '新申诉': 'New Appeal',
            '申诉': 'Appeal',
            '提交申诉': 'Submit Appeal',
            '申诉Type': 'Appeal Type',
            '请选择申诉Type': 'Please select appeal type',
            '误报': 'False Positive',
            '正常Email被标记为Phishing Email': 'Normal email marked as phishing email',
            '漏报': 'False Negative',
            'Phishing Email未被检测': 'Phishing email not detected',
            '分析Error': 'Analysis Error',
            '分析结果有误': 'Analysis result is incorrect',
            '其他问题': 'Other Issues',
            'Email Content或分析ID': 'Email Content or Analysis ID',
            '请粘贴相关Email Content或提供分析ID': 'Please paste relevant email content or provide analysis ID',
            '申诉说明': 'Appeal Description',
            '请详细说明申诉原因和相关情况': 'Please describe the appeal reason and relevant circumstances in detail',
            '提交中...': 'Submitting...',
            '申诉记录': 'Appeal Records',
            '暂无申诉记录': 'No appeal records',
            '申诉ID': 'Appeal ID',
            '提交时间': 'Submitted',
            'Administrator回复': 'Administrator Reply',
            '回复时间': 'Reply Time',
            '撤销申诉': 'Withdraw Appeal',
            '申诉提交Success！我们会尽快处理您的申诉。': 'Appeal submitted successfully! We will process your appeal as soon as possible.',
            '申诉提交Failed，请重试': 'Appeal submission failed, please try again',
            'Are you sure you want to撤销这个申诉吗？': 'Are you sure you want to withdraw this appeal?',
            '申诉已撤销': 'Appeal withdrawn',
            '撤销Failed，请重试': 'Withdrawal failed, please try again',
            
            # UserProfileView.vue
            '资料': 'Profile',
            '管理您的个人': 'Manage your personal',
            '和账户设置': 'and account settings',
            '名字': 'First Name',
            '姓氏': 'Last Name',
            'Email Address无法修改': 'Email address cannot be modified',
            'User角色': 'User Role',
            '注册时间': 'Registration Time',
            '更新中...': 'Updating...',
            '更新资料': 'Update Profile',
            '资料更新Success！': 'Profile updated successfully!',
            '更新Failed，请重试': 'Update failed, please try again',
            
            # UserSettingsView.vue
            '设置': 'Settings',
            '管理您的账户偏好设置和': 'Manage your account preferences and',
            '选项': 'options',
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
            '修改Password': 'Change Password',
            '当前Password': 'Current Password',
            '新Password': 'New Password',
            '确认新Password': 'Confirm New Password',
            '修改中...': 'Changing...',
            '会话超时': 'Session Timeout',
            '自动登出时间（分钟）': 'Auto logout time (minutes)',
            '分钟': 'minutes',
            '小时': 'hour',
            'Email通知': 'Email Notifications',
            'Email分析结果通知': 'Email analysis result notifications',
            '安全警报通知': 'Security alert notifications',
            '系统更新通知': 'System update notifications',
            '保存中...': 'Saving...',
            '保存设置': 'Save Settings',
            '设置保存Success！': 'Settings saved successfully!',
            '保存Failed，请重试': 'Save failed, please try again',
            '新Password和确认Password不匹配': 'New password and confirm password do not match',
            'Password修改Success！': 'Password changed successfully!',
            'Password修改Failed': 'Password change failed',
            
            # AuditLogsView.vue
            '事件': 'Event',
            '所有': 'All',
            '登出': 'Logout',
            '管理': 'Management',
            '系统配置': 'System Configuration',
            '筛选条件已应用': 'Filter conditions applied',
            '筛选条件已Reset': 'Filter conditions reset',
            '日志Export功能开发Medium...': 'Log export feature under development...',
            '日志已Refresh': 'Logs refreshed',
            '详细信息': 'Details',
            
            # ModelManagementView.vue
            '模型管理': 'Model Management',
            '管理和监控': 'Manage and monitor',
            '模型性能': 'model performance',
            '配置和版本': 'configuration and versions',
            '系统': 'System',
            '正常运行': 'Running Normally',
            '平均响应时间': 'Average Response Time',
            '秒': 'seconds',
            '今日分析': 'Today Analysis',
            '次': 'times',
            'Threat检测模型': 'Threat Detection Model',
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
            '配置已保存': 'Configuration saved',
            '配置保存Failed': 'Configuration save failed',
            '配置已重置为默认值': 'Configuration reset to default values',
            'Are you sure you want to重启AI模型吗？这将暂时中断服务。': 'Are you sure you want to restart the AI model? This will temporarily interrupt service.',
            'AI模型重启中，请稍候...': 'AI model restarting, please wait...',
            '模型重启Failed': 'Model restart failed',
            '模型更新功能开发中...': 'Model update feature under development...',
            '模型更新Failed': 'Model update failed',
            '诊断测试运行中...': 'Diagnostic test running...',
            '诊断测试Failed': 'Diagnostic test failed',
            '性能指标导出功能开发中...': 'Performance metrics export feature under development...',
            
            # Common terms
            '已验证': 'Verified',
            '待处理': 'Pending',
            '审核中': 'In Review',
            '已解决': 'Resolved',
            '已拒绝': 'Rejected',
            '未知': 'Unknown',
            '从未': 'Never',
            '条记录': 'records',
            '共': 'Total',
            '条': 'items',
            '显示': 'Showing',
            '到': 'to',
        }
        
        # Apply replacements
        for chinese, english in replacements.items():
            content = content.replace(chinese, english)
        
        # Write back if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
    
    return False

def main():
    print("🔧 Quick Chinese Text Fix")
    print("=" * 30)
    
    # Files that need fixing
    files_to_fix = [
        'src/views/BlacklistManagementView.vue',
        'src/views/UserAppealsView.vue',
        'src/views/UserProfileView.vue',
        'src/views/UserSettingsView.vue',
        'src/views/WhitelistManagementView.vue',
        'src/views/admin/AuditLogsView.vue',
        'src/views/admin/ModelManagementView.vue'
    ]
    
    fixed_count = 0
    for file_path in files_to_fix:
        if os.path.exists(file_path):
            if fix_file(file_path):
                print(f"✅ Fixed: {file_path}")
                fixed_count += 1
            else:
                print(f"⚪ No changes: {file_path}")
        else:
            print(f"❌ Not found: {file_path}")
    
    print(f"\n🎉 Fixed {fixed_count} files")
    
    # Verify no Chinese text remains
    print("\n🔍 Verifying...")
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    remaining_files = []
    
    for file_path in files_to_fix:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                matches = chinese_pattern.findall(content)
                if matches:
                    remaining_files.append((file_path, matches[:3]))  # Show first 3 matches
            except:
                pass
    
    if remaining_files:
        print(f"⚠️ {len(remaining_files)} files still have Chinese text:")
        for file_path, matches in remaining_files:
            print(f"  - {file_path}: {matches}")
    else:
        print("✅ All Chinese text successfully removed!")

if __name__ == "__main__":
    main()
