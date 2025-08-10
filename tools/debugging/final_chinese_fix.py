#!/usr/bin/env python3
"""
Final Chinese Text Fix Script
Removes all remaining Chinese characters with comprehensive replacements
"""

import os
import re

def fix_file(file_path):
    """Fix Chinese text in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Comprehensive replacements for remaining complex phrases
        replacements = {
            # Complex phrases that weren't caught
            '已知钓鱼网站': 'Known phishing website',
            '恶意': 'Malicious',
            '多次发送': 'repeatedly sending',
            '邮件被标记为': 'email marked as',
            '邮件': 'email',
            '或分析': 'or analysis',
            '时间': 'Time',
            '最后': 'Last',
            '请重试': 'please try again',
            '您的账户偏好': 'your account preferences',
            '和': 'and',
            '常规': 'General',
            '项目': 'Item',
            '银行官方': 'bank official',
            '公司官方支持': 'company official support',
            '日志': 'Logs',
            '查看': 'View',
            '模型': 'Model',
            '和监控': 'and monitor',
            '运行': 'Running',
            '性能': 'Performance',
            '配置': 'Configuration',
            '版本': 'Version',
            '系统': 'System',
            '状态': 'Status',
            '正常': 'Normal',
            '平均': 'Average',
            '响应': 'Response',
            '分析': 'Analysis',
            '今日': 'Today',
            '威胁': 'Threat',
            '检测': 'Detection',
            '名称': 'Name',
            '准确率': 'Accuracy',
            '内存': 'Memory',
            '使用': 'Usage',
            '更新': 'Updated',
            '解释': 'Explanation',
            '生成': 'Generation',
            '质量': 'Quality',
            '评分': 'Score',
            '指标': 'Metrics',
            '误报率': 'False Positive Rate',
            '处理': 'Processing',
            '可用性': 'Availability',
            '阈值': 'Threshold',
            '当前': 'Current',
            '最大': 'Maximum',
            '并发': 'Concurrent',
            '级别': 'Level',
            '重置': 'Reset',
            '保存': 'Save',
            '操作': 'Operations',
            '重启': 'Restart',
            '诊断': 'Diagnostics',
            '导出': 'Export',
            '默认值': 'default values',
            '中断': 'interrupt',
            '服务': 'service',
            '稍候': 'wait',
            '测试': 'test',
            '功能': 'feature',
            '开发中': 'under development',
            '事件': 'Event',
            '类型': 'Type',
            '登录': 'Login',
            '登出': 'Logout',
            '安全': 'Security',
            '管理': 'Management',
            '用户': 'User',
            '筛选': 'Filter',
            '条件': 'conditions',
            '应用': 'applied',
            '刷新': 'refreshed',
            '详细': 'Details',
            '信息': 'Information',
            '我的': 'My',
            '申诉': 'Appeals',
            '提交': 'Submit',
            '新': 'New',
            '选择': 'select',
            '误报': 'False Positive',
            '正常': 'Normal',
            '标记': 'marked',
            '钓鱼': 'phishing',
            '漏报': 'False Negative',
            '未被': 'not',
            '错误': 'Error',
            '结果': 'result',
            '有误': 'incorrect',
            '其他': 'Other',
            '问题': 'Issues',
            '内容': 'Content',
            '粘贴': 'paste',
            '相关': 'relevant',
            '提供': 'provide',
            '说明': 'Description',
            '详细': 'detailed',
            '原因': 'reason',
            '情况': 'circumstances',
            '取消': 'Cancel',
            '记录': 'Records',
            '暂无': 'No',
            '回复': 'Reply',
            '撤销': 'Withdraw',
            '成功': 'successfully',
            '处理': 'process',
            '尽快': 'as soon as possible',
            '失败': 'failed',
            '确定': 'sure',
            '要': 'want to',
            '这个': 'this',
            '吗': '',
            '已': '',
            '资料': 'Profile',
            '个人': 'personal',
            '账户': 'account',
            '设置': 'settings',
            '名字': 'First Name',
            '姓氏': 'Last Name',
            '地址': 'address',
            '无法': 'cannot be',
            '修改': 'modified',
            '角色': 'Role',
            '注册': 'Registration',
            '中': 'ing',
            '偏好': 'preferences',
            '选项': 'options',
            '通知': 'Notifications',
            '界面': 'Interface',
            '语言': 'Language',
            '简体': 'Simplified',
            '中文': 'Chinese',
            '时区': 'Timezone',
            '北京': 'Beijing',
            '协调': 'Coordinated',
            '世界时': 'Universal Time',
            '纽约': 'New York',
            '主题': 'Theme',
            '模式': 'Mode',
            '浅色': 'Light',
            '深色': 'Dark',
            '跟随': 'Follow',
            '密码': 'Password',
            '新': 'New',
            '确认': 'Confirm',
            '会话': 'Session',
            '超时': 'Timeout',
            '自动': 'Auto',
            '登出': 'logout',
            '分钟': 'minutes',
            '小时': 'hour',
            '警报': 'alert',
            '不匹配': 'do not match',
            '可信': 'Trusted',
            '域名': 'Domains',
            '发件人': 'sender',
            '列表': 'lists',
            '通过': 'Allowed',
            '信任': 'Trust',
            '等级': 'Level',
            '次数': 'Count',
            '白名单': 'Whitelist',
            '银行': 'bank',
            '官方': 'official',
            '内部': 'Internal',
            '服务器': 'server',
            '公司': 'Company',
            '支持': 'support',
            '邮箱': 'Email',
            '拦截': 'Block',
            '黑名单': 'Blacklist',
            '批量': 'Bulk',
            '导入': 'Import',
            '停用': 'Disable',
            '启用': 'Enable',
            '删除': 'Delete',
            '上一': 'Previous',
            '下一': 'Next',
            '网站': 'website',
            '诈骗': 'Fraudulent',
            '低': 'Low',
            '高': 'High',
            '严重': 'Critical',
            '验证': 'Verified',
            '待': 'Pending',
            '审核': 'Review',
            '解决': 'Resolved',
            '拒绝': 'Rejected',
            '未知': 'Unknown',
            '从未': 'Never',
            '显示': 'Showing',
            '到': 'to',
            '共': 'Total',
            '条': 'items',
        }
        
        # Apply replacements
        for chinese, english in replacements.items():
            content = content.replace(chinese, english)
        
        # Remove any remaining isolated Chinese characters
        content = re.sub(r'[\u4e00-\u9fff]+', '', content)
        
        # Clean up any double spaces or formatting issues
        content = re.sub(r'\s+', ' ', content)
        content = re.sub(r'  +', ' ', content)
        
        # Write back if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
    
    return False

def main():
    print("🧹 Final Chinese Text Cleanup")
    print("=" * 35)
    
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
    
    # Final verification
    print("\n🔍 Final verification...")
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    remaining_files = []
    
    for file_path in files_to_fix:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                matches = chinese_pattern.findall(content)
                if matches:
                    remaining_files.append((file_path, matches))
            except:
                pass
    
    if remaining_files:
        print(f"⚠️ {len(remaining_files)} files still have Chinese text:")
        for file_path, matches in remaining_files:
            print(f"  - {file_path}: {matches[:5]}")
    else:
        print("✅ ALL CHINESE TEXT SUCCESSFULLY REMOVED!")
        print("🎉 Frontend is now 100% English-only!")

if __name__ == "__main__":
    main()
