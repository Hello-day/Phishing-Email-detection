#!/usr/bin/env python3
"""
Comprehensive Chinese Text Scanner and Replacer
Systematically finds and replaces all Chinese characters in Vue.js frontend components
"""

import os
import re
import json
from typing import Dict, List, Tuple

class ChineseTextScanner:
    def __init__(self, frontend_dir: str = "src"):
        self.frontend_dir = frontend_dir
        self.chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
        self.files_processed = 0
        self.chinese_instances = []
        self.translations = self._load_translations()
    
    def _load_translations(self) -> Dict[str, str]:
        """Load comprehensive Chinese to English translations"""
        return {
            # Navigation and Menu Items
            '仪表板': 'Dashboard',
            '邮件分析': 'Email Analysis',
            '黑名单管理': 'Blacklist Management',
            '白名单管理': 'Whitelist Management',
            '申诉管理': 'Appeal Management',
            '用户管理': 'User Management',
            '审计日志': 'Audit Logs',
            '系统设置': 'System Settings',
            '个人资料': 'Profile',
            '帮助支持': 'Help & Support',
            
            # User Interface Elements
            '登录': 'Login',
            '注册': 'Register',
            '退出': 'Logout',
            '保存': 'Save',
            '取消': 'Cancel',
            '确认': 'Confirm',
            '删除': 'Delete',
            '编辑': 'Edit',
            '添加': 'Add',
            '创建': 'Create',
            '更新': 'Update',
            '搜索': 'Search',
            '筛选': 'Filter',
            '导出': 'Export',
            '导入': 'Import',
            '上传': 'Upload',
            '下载': 'Download',
            '刷新': 'Refresh',
            '重置': 'Reset',
            '提交': 'Submit',
            '返回': 'Back',
            '下一步': 'Next',
            '上一步': 'Previous',
            '完成': 'Complete',
            '关闭': 'Close',
            
            # Status and States
            '活跃': 'Active',
            '非活跃': 'Inactive',
            '待验证': 'Pending',
            '已暂停': 'Suspended',
            '已激活': 'Activated',
            '已禁用': 'Disabled',
            '在线': 'Online',
            '离线': 'Offline',
            '成功': 'Success',
            '失败': 'Failed',
            '错误': 'Error',
            '警告': 'Warning',
            '信息': 'Info',
            '正常': 'Normal',
            '异常': 'Abnormal',
            
            # User Roles
            '超级管理员': 'Super Administrator',
            '管理员': 'Administrator',
            '安全分析师': 'Security Analyst',
            '普通用户': 'User',
            '用户': 'User',
            
            # Email Analysis
            '钓鱼邮件': 'Phishing Email',
            '正常邮件': 'Legitimate Email',
            '可疑邮件': 'Suspicious Email',
            '高风险': 'High Risk',
            '中风险': 'Medium Risk',
            '低风险': 'Low Risk',
            '安全': 'Safe',
            '威胁': 'Threat',
            '检测结果': 'Detection Result',
            '置信度': 'Confidence',
            '分析报告': 'Analysis Report',
            
            # Form Fields and Labels
            '邮箱地址': 'Email Address',
            '用户名': 'Username',
            '密码': 'Password',
            '确认密码': 'Confirm Password',
            '姓名': 'Name',
            '电话': 'Phone',
            '地址': 'Address',
            '描述': 'Description',
            '备注': 'Notes',
            '标题': 'Title',
            '内容': 'Content',
            '类型': 'Type',
            '状态': 'Status',
            '角色': 'Role',
            '权限': 'Permission',
            '创建时间': 'Created',
            '更新时间': 'Updated',
            '最后登录': 'Last Login',
            
            # Messages and Notifications
            '操作成功': 'Operation successful',
            '操作失败': 'Operation failed',
            '保存成功': 'Saved successfully',
            '删除成功': 'Deleted successfully',
            '更新成功': 'Updated successfully',
            '创建成功': 'Created successfully',
            '登录成功': 'Login successful',
            '登录失败': 'Login failed',
            '注册成功': 'Registration successful',
            '注册失败': 'Registration failed',
            '密码错误': 'Incorrect password',
            '用户不存在': 'User does not exist',
            '权限不足': 'Insufficient permissions',
            '请输入': 'Please enter',
            '请选择': 'Please select',
            '必填项': 'Required field',
            '格式错误': 'Invalid format',
            '网络错误': 'Network error',
            '服务器错误': 'Server error',
            '加载中': 'Loading',
            '处理中': 'Processing',
            '请稍候': 'Please wait',
            
            # Pagination and Lists
            '第': 'Page',
            '页': '',
            '共': 'Total',
            '条': 'items',
            '记录': 'records',
            '显示': 'Showing',
            '到': 'to',
            '上一页': 'Previous',
            '下一页': 'Next',
            '首页': 'First',
            '末页': 'Last',
            '每页': 'Per page',
            '总计': 'Total',
            
            # Time and Date
            '今天': 'Today',
            '昨天': 'Yesterday',
            '明天': 'Tomorrow',
            '本周': 'This week',
            '本月': 'This month',
            '本年': 'This year',
            '小时前': 'hours ago',
            '分钟前': 'minutes ago',
            '秒前': 'seconds ago',
            '天前': 'days ago',
            '从未': 'Never',
            
            # Security Terms
            '安全中心': 'Security Center',
            '威胁检测': 'Threat Detection',
            '安全策略': 'Security Policy',
            '风险评估': 'Risk Assessment',
            '安全事件': 'Security Event',
            '入侵检测': 'Intrusion Detection',
            '防火墙': 'Firewall',
            '访问控制': 'Access Control',
            '身份验证': 'Authentication',
            '授权': 'Authorization',
            '加密': 'Encryption',
            '解密': 'Decryption',
            
            # Common Phrases
            '确定要': 'Are you sure you want to',
            '此操作不可撤销': 'This action cannot be undone',
            '请确认': 'Please confirm',
            '操作确认': 'Confirm operation',
            '数据加载失败': 'Failed to load data',
            '网络连接失败': 'Network connection failed',
            '请检查网络设置': 'Please check network settings',
            '功能开发中': 'Feature under development',
            '暂无数据': 'No data available',
            '暂无权限': 'No permission',
            '访问被拒绝': 'Access denied',
            '页面不存在': 'Page not found',
            '服务不可用': 'Service unavailable',
        }
    
    def scan_file(self, file_path: str) -> List[Tuple[int, str, str]]:
        """Scan a single file for Chinese characters"""
        chinese_found = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                matches = self.chinese_pattern.finditer(line)
                for match in matches:
                    chinese_text = match.group()
                    chinese_found.append((line_num, chinese_text, line.strip()))
            
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
        
        return chinese_found
    
    def scan_directory(self) -> Dict[str, List[Tuple[int, str, str]]]:
        """Scan all Vue, TypeScript, and JavaScript files for Chinese characters"""
        results = {}
        
        for root, dirs, files in os.walk(self.frontend_dir):
            for file in files:
                if file.endswith(('.vue', '.ts', '.js')):
                    file_path = os.path.join(root, file)
                    chinese_instances = self.scan_file(file_path)
                    
                    if chinese_instances:
                        relative_path = os.path.relpath(file_path, self.frontend_dir)
                        results[relative_path] = chinese_instances
                        self.files_processed += 1
        
        return results
    
    def replace_chinese_in_file(self, file_path: str) -> bool:
        """Replace Chinese text in a single file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # Replace each Chinese phrase with English
            for chinese, english in self.translations.items():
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
                (r'共(\d+)条记录', r'Total \1 records'),
                (r'显示第(\d+)到第(\d+)条', r'Showing \1 to \2'),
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
    
    def generate_report(self, scan_results: Dict[str, List[Tuple[int, str, str]]]) -> str:
        """Generate a detailed report of Chinese text found"""
        report = []
        report.append("# Chinese Text Detection Report")
        report.append(f"**Scan Date**: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**Files Scanned**: {self.files_processed}")
        report.append(f"**Files with Chinese Text**: {len(scan_results)}")
        report.append("")
        
        total_instances = sum(len(instances) for instances in scan_results.values())
        report.append(f"**Total Chinese Text Instances**: {total_instances}")
        report.append("")
        
        if scan_results:
            report.append("## Files with Chinese Text")
            report.append("")
            
            for file_path, instances in scan_results.items():
                report.append(f"### {file_path}")
                report.append(f"**Instances found**: {len(instances)}")
                report.append("")
                
                for line_num, chinese_text, line_content in instances:
                    report.append(f"- **Line {line_num}**: `{chinese_text}`")
                    report.append(f"  ```")
                    report.append(f"  {line_content}")
                    report.append(f"  ```")
                    report.append("")
        else:
            report.append("✅ **No Chinese text found!**")
        
        return "\n".join(report)

def main():
    print("🔍 Comprehensive Chinese Text Scanner")
    print("=" * 50)
    
    scanner = ChineseTextScanner()
    
    # First, scan for Chinese text
    print("📊 Scanning frontend files for Chinese characters...")
    scan_results = scanner.scan_directory()
    
    # Generate and save report
    report = scanner.generate_report(scan_results)
    with open("chinese_text_scan_report.md", "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"📋 Scan complete! Report saved to: chinese_text_scan_report.md")
    print(f"📁 Files scanned: {scanner.files_processed}")
    print(f"🔤 Files with Chinese text: {len(scan_results)}")
    
    if scan_results:
        print("\n🔧 Starting automatic replacement...")
        replaced_files = 0
        
        for file_path in scan_results.keys():
            full_path = os.path.join(scanner.frontend_dir, file_path)
            if scanner.replace_chinese_in_file(full_path):
                replaced_files += 1
                print(f"✅ Replaced Chinese text in: {file_path}")
        
        print(f"\n🎉 Replacement complete! {replaced_files} files updated.")
        
        # Re-scan to verify
        print("\n🔍 Re-scanning to verify...")
        final_scan = scanner.scan_directory()
        
        if final_scan:
            print(f"⚠️ {len(final_scan)} files still contain Chinese text")
            print("Manual review may be required for complex cases")
        else:
            print("✅ All Chinese text successfully replaced!")
    else:
        print("✅ No Chinese text found - frontend is already English-only!")

if __name__ == "__main__":
    main()
