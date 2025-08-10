#!/usr/bin/env python3
"""
Fix Chinese Text Script
Systematically replaces all Chinese text with English translations
"""

import os
import re
import sys

# Chinese to English translations
TRANSLATIONS = {
    # Common UI elements
    '管理员仪表板': 'Admin Dashboard',
    '系统管理和监控中心': 'System Management and Monitoring Center',
    '申诉管理': 'Appeal Management',
    '审核和处理用户提交的邮件分析申诉': 'Review and process user-submitted email analysis appeals',
    '审计日志': 'Audit Logs',
    '查看系统活动记录和安全事件日志': 'View system activity records and security event logs',
    '用户管理': 'User Management',
    '管理系统用户账户、角色和权限': 'Manage system user accounts, roles and permissions',
    'AI模型管理': 'AI Model Management',
    '管理和监控AI模型性能、配置和版本': 'Manage and monitor AI model performance, configuration and versions',
    '黑名单管理': 'Blacklist Management',
    '管理威胁域名、IP地址和恶意发件人列表': 'Manage threat domains, IP addresses and malicious sender lists',
    '白名单管理': 'Whitelist Management',
    '管理可信域名、IP地址和发件人列表': 'Manage trusted domains, IP addresses and sender lists',
    '我的申诉': 'My Appeals',
    '提交和管理您的邮件分析结果申诉': 'Submit and manage your email analysis result appeals',
    '用户资料': 'User Profile',
    '管理您的个人信息和账户设置': 'Manage your personal information and account settings',
    '用户设置': 'User Settings',
    '管理您的账户偏好设置和安全选项': 'Manage your account preferences and security options',
    
    # Status and labels
    '待处理': 'Pending',
    '审核中': 'In Review',
    '已解决': 'Resolved',
    '已拒绝': 'Rejected',
    '已批准': 'Approved',
    '活跃': 'Active',
    '非活跃': 'Inactive',
    '待验证': 'Pending Verification',
    '已暂停': 'Suspended',
    '正常运行': 'Running',
    '已连接': 'Connected',
    '正常': 'Normal',
    
    # User roles
    '普通用户': 'Regular User',
    '安全分析师': 'Security Analyst',
    '管理员': 'Administrator',
    '超级管理员': 'Super Administrator',
    
    # Types and categories
    '域名': 'Domain',
    'IP地址': 'IP Address',
    '邮箱': 'Email',
    '邮箱地址': 'Email Address',
    '威胁域名': 'Threat Domains',
    '恶意IP': 'Malicious IPs',
    '恶意邮箱': 'Malicious Emails',
    '可信域名': 'Trusted Domains',
    '可信IP': 'Trusted IPs',
    '可信邮箱': 'Trusted Emails',
    
    # Actions and buttons
    '创建用户': 'Create User',
    '编辑': 'Edit',
    '删除': 'Delete',
    '暂停': 'Suspend',
    '激活': 'Activate',
    '启用': 'Enable',
    '停用': 'Disable',
    '保存': 'Save',
    '取消': 'Cancel',
    '重置': 'Reset',
    '搜索': 'Search',
    '导出': 'Export',
    '导入': 'Import',
    '刷新': 'Refresh',
    '应用筛选': 'Apply Filters',
    '重置筛选': 'Reset Filters',
    '批量导入': 'Bulk Import',
    '批量操作': 'Bulk Operations',
    
    # Time and dates
    '今日': 'Today',
    '昨天': 'Yesterday',
    '本月': 'This Month',
    '今日事件': 'Today\'s Events',
    '用户活动': 'User Activity',
    '安全事件': 'Security Events',
    '失败登录': 'Failed Logins',
    '最后登录': 'Last Login',
    '创建时间': 'Created Time',
    '添加时间': 'Added Time',
    '注册时间': 'Registration Time',
    '提交时间': 'Submission Time',
    '回复时间': 'Response Time',
    '处理时间': 'Processing Time',
    
    # Form fields
    '邮件内容': 'Email Content',
    '申诉说明': 'Appeal Description',
    '申诉原因': 'Appeal Reason',
    '管理员回复': 'Admin Response',
    '用户名': 'Username',
    '密码': 'Password',
    '确认密码': 'Confirm Password',
    '当前密码': 'Current Password',
    '新密码': 'New Password',
    '名字': 'First Name',
    '姓氏': 'Last Name',
    '邮箱': 'Email',
    
    # Messages and notifications
    '操作成功': 'Operation Successful',
    '操作失败': 'Operation Failed',
    '保存成功': 'Saved Successfully',
    '保存失败': 'Save Failed',
    '删除成功': 'Deleted Successfully',
    '删除失败': 'Delete Failed',
    '更新成功': 'Updated Successfully',
    '更新失败': 'Update Failed',
    '提交成功': 'Submitted Successfully',
    '提交失败': 'Submission Failed',
    
    # Placeholders
    '请输入': 'Please enter',
    '请选择': 'Please select',
    '搜索用户': 'Search users',
    '搜索申诉': 'Search appeals',
    '搜索域名': 'Search domains',
    
    # Numbers and counts
    '总用户数': 'Total Users',
    '邮件分析': 'Email Analyses',
    '威胁检测': 'Threats Detected',
    '拦截次数': 'Block Count',
    '通过次数': 'Pass Count',
    '今日拦截': 'Today\'s Blocks',
    '今日通过': 'Today\'s Passes',
    
    # System components
    'AI模型状态': 'AI Model Status',
    '数据库连接': 'Database Connection',
    'API服务': 'API Service',
    '系统负载': 'System Load',
    '系统状态': 'System Status',
    '性能指标': 'Performance Metrics',
    '模型配置': 'Model Configuration',
    '模型操作': 'Model Operations',
    
    # Appeal types
    '误报申诉': 'False Positive Appeal',
    '漏报申诉': 'False Negative Appeal',
    '分析错误': 'Analysis Error',
    '其他问题': 'Other Issues',
    
    # Threat levels
    '低': 'Low',
    '中': 'Medium',
    '高': 'High',
    '严重': 'Critical',
    '紧急': 'Urgent',
    
    # Common phrases
    '暂无数据': 'No Data',
    '暂无记录': 'No Records',
    '加载中': 'Loading',
    '处理中': 'Processing',
    '提交中': 'Submitting',
    '保存中': 'Saving',
    '更新中': 'Updating',
    '删除中': 'Deleting',
    
    # Pagination
    '上一页': 'Previous',
    '下一页': 'Next',
    '显示': 'Showing',
    '条记录': 'records',
    '共': 'Total',
    
    # Settings
    '常规设置': 'General Settings',
    '安全设置': 'Security Settings',
    '通知设置': 'Notification Settings',
    '界面语言': 'Interface Language',
    '时区': 'Timezone',
    '主题模式': 'Theme Mode',
    '浅色模式': 'Light Mode',
    '深色模式': 'Dark Mode',
    '跟随系统': 'Follow System',
    
    # Error messages
    '访问被拒绝': 'Access Denied',
    '权限不足': 'Insufficient Permissions',
    '未知错误': 'Unknown Error',
    '网络错误': 'Network Error',
    '服务器错误': 'Server Error',
    
    # Misc
    '未知': 'Unknown',
    '从未': 'Never',
    '详情': 'Details',
    '查看详情': 'View Details',
    '确定': 'Confirm',
    '确认': 'Confirm',
    '是': 'Yes',
    '否': 'No',
}

def replace_chinese_in_file(file_path):
    """Replace Chinese text in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Replace each Chinese phrase with English
        for chinese, english in TRANSLATIONS.items():
            content = content.replace(chinese, english)
        
        # Additional regex replacements for common patterns
        patterns = [
            (r'(\d+)天前', r'\1 days ago'),
            (r'(\d+)小时前', r'\1 hours ago'),
            (r'(\d+)分钟前', r'\1 minutes ago'),
            (r'(\d+)秒前', r'\1 seconds ago'),
            (r'(\d+)次', r'\1 times'),
            (r'(\d+)条', r'\1 items'),
            (r'第(\d+)页', r'Page \1'),
            (r'共(\d+)页', r'Total \1 pages'),
        ]
        
        for pattern, replacement in patterns:
            content = re.sub(pattern, replacement, content)
        
        # Only write if content changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Updated: {file_path}")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return False

def main():
    """Main function to process all Vue files"""
    print("🔄 Fixing Chinese text in frontend files...")
    
    frontend_dir = "frontend/src"
    if not os.path.exists(frontend_dir):
        print(f"❌ Frontend directory not found: {frontend_dir}")
        return False
    
    updated_files = 0
    total_files = 0
    
    # Process all Vue, TypeScript, and JavaScript files
    for root, dirs, files in os.walk(frontend_dir):
        for file in files:
            if file.endswith(('.vue', '.ts', '.js')):
                file_path = os.path.join(root, file)
                total_files += 1
                
                if replace_chinese_in_file(file_path):
                    updated_files += 1
    
    print(f"\n📊 Summary:")
    print(f"   Total files processed: {total_files}")
    print(f"   Files updated: {updated_files}")
    print(f"   Files unchanged: {total_files - updated_files}")
    
    if updated_files > 0:
        print(f"\n✅ Successfully updated {updated_files} files!")
    else:
        print(f"\n✅ All files are already in English!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
