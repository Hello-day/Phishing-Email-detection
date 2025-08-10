#!/usr/bin/env python3
"""
Complete Chinese Text Fix Script
Final comprehensive fix for all remaining Chinese text
"""

import os
import re
import sys

def fix_mixed_text(content):
    """Fix mixed Chinese-English text patterns"""
    
    # Fix specific mixed patterns found in the codebase
    patterns = [
        # Mixed patterns
        (r'Today事件', "Today's Events"),
        (r'User Activity', 'User Activity'),
        (r'Security Events', 'Security Events'),
        (r'Failed Logins', 'Failed Logins'),
        (r'开始日期', 'Start Date'),
        (r'结束日期', 'End Date'),
        (r'事件类型', 'Event Type'),
        (r'用户操作', 'User Operations'),
        (r'安全事件', 'Security Events'),
        (r'系统事件', 'System Events'),
        (r'登录事件', 'Login Events'),
        (r'申诉事件', 'Appeal Events'),
        (r'所有类型', 'All Types'),
        (r'所有用户', 'All Users'),
        (r'所有状态', 'All Status'),
        (r'所有优先级', 'All Priorities'),
        (r'搜索日志', 'Search logs'),
        (r'搜索用户', 'Search users'),
        (r'搜索申诉', 'Search appeals'),
        (r'搜索域名', 'Search domains'),
        (r'导出日志', 'Export Logs'),
        (r'导出报告', 'Export Report'),
        (r'清除筛选', 'Clear Filters'),
        (r'应用筛选', 'Apply Filters'),
        (r'重置筛选', 'Reset Filters'),
        (r'批量操作', 'Bulk Operations'),
        (r'批量删除', 'Bulk Delete'),
        (r'批量导入', 'Bulk Import'),
        (r'批量导出', 'Bulk Export'),
        (r'选择全部', 'Select All'),
        (r'取消选择', 'Deselect All'),
        (r'确认删除', 'Confirm Delete'),
        (r'确认操作', 'Confirm Operation'),
        (r'操作成功', 'Operation Successful'),
        (r'操作失败', 'Operation Failed'),
        (r'加载中\.\.\.', 'Loading...'),
        (r'处理中\.\.\.', 'Processing...'),
        (r'提交中\.\.\.', 'Submitting...'),
        (r'保存中\.\.\.', 'Saving...'),
        (r'删除中\.\.\.', 'Deleting...'),
        (r'更新中\.\.\.', 'Updating...'),
        (r'暂无数据', 'No Data'),
        (r'暂无记录', 'No Records'),
        (r'暂无日志', 'No Logs'),
        (r'暂无用户', 'No Users'),
        (r'暂无申诉', 'No Appeals'),
        (r'数据加载失败', 'Data Loading Failed'),
        (r'网络连接失败', 'Network Connection Failed'),
        (r'服务器错误', 'Server Error'),
        (r'权限不足', 'Insufficient Permissions'),
        (r'访问被拒绝', 'Access Denied'),
        (r'登录失败', 'Login Failed'),
        (r'注册失败', 'Registration Failed'),
        (r'密码错误', 'Password Incorrect'),
        (r'用户名已存在', 'Username Already Exists'),
        (r'邮箱已存在', 'Email Already Exists'),
        (r'验证码错误', 'Verification Code Incorrect'),
        (r'验证码已过期', 'Verification Code Expired'),
        (r'请输入用户名', 'Please enter username'),
        (r'请输入密码', 'Please enter password'),
        (r'请输入邮箱', 'Please enter email'),
        (r'请选择角色', 'Please select role'),
        (r'请选择状态', 'Please select status'),
        (r'请选择类型', 'Please select type'),
        (r'请选择优先级', 'Please select priority'),
        (r'请输入搜索关键词', 'Please enter search keywords'),
        (r'请选择日期范围', 'Please select date range'),
        (r'请确认操作', 'Please confirm operation'),
        (r'确定要删除吗？', 'Are you sure you want to delete?'),
        (r'确定要暂停吗？', 'Are you sure you want to suspend?'),
        (r'确定要激活吗？', 'Are you sure you want to activate?'),
        (r'确定要重置吗？', 'Are you sure you want to reset?'),
        (r'此操作不可撤销', 'This operation cannot be undone'),
        (r'请谨慎操作', 'Please operate carefully'),
        (r'操作提示', 'Operation Tip'),
        (r'系统提示', 'System Tip'),
        (r'安全提示', 'Security Tip'),
        (r'温馨提示', 'Friendly Tip'),
        (r'注意事项', 'Notes'),
        (r'使用说明', 'Usage Instructions'),
        (r'帮助文档', 'Help Documentation'),
        (r'常见问题', 'FAQ'),
        (r'联系我们', 'Contact Us'),
        (r'关于我们', 'About Us'),
        (r'版本信息', 'Version Information'),
        (r'更新日志', 'Update Log'),
        (r'隐私政策', 'Privacy Policy'),
        (r'服务条款', 'Terms of Service'),
        (r'用户协议', 'User Agreement'),
        (r'免责声明', 'Disclaimer'),
        (r'版权声明', 'Copyright Notice'),
        
        # Time-related patterns
        (r'(\d+)天前', r'\1 days ago'),
        (r'(\d+)小时前', r'\1 hours ago'),
        (r'(\d+)分钟前', r'\1 minutes ago'),
        (r'(\d+)秒前', r'\1 seconds ago'),
        (r'刚刚', 'Just now'),
        (r'今天', 'Today'),
        (r'昨天', 'Yesterday'),
        (r'前天', 'Day before yesterday'),
        (r'本周', 'This week'),
        (r'上周', 'Last week'),
        (r'本月', 'This month'),
        (r'上月', 'Last month'),
        (r'今年', 'This year'),
        (r'去年', 'Last year'),
        
        # Number patterns
        (r'第(\d+)页', r'Page \1'),
        (r'共(\d+)页', r'Total \1 pages'),
        (r'共(\d+)条', r'Total \1 items'),
        (r'显示(\d+)-(\d+)条', r'Showing \1-\2'),
        (r'每页(\d+)条', r'\1 per page'),
        (r'(\d+)条记录', r'\1 records'),
        (r'(\d+)个结果', r'\1 results'),
        (r'(\d+)次操作', r'\1 operations'),
        (r'(\d+)次登录', r'\1 logins'),
        (r'(\d+)次失败', r'\1 failures'),
        (r'(\d+)次成功', r'\1 successes'),
        
        # Status patterns
        (r'状态：(\w+)', r'Status: \1'),
        (r'类型：(\w+)', r'Type: \1'),
        (r'优先级：(\w+)', r'Priority: \1'),
        (r'角色：(\w+)', r'Role: \1'),
        (r'权限：(\w+)', r'Permission: \1'),
        (r'级别：(\w+)', r'Level: \1'),
        
        # Mixed English-Chinese patterns that might have been created
        (r'Please enter解决方案和回复内容：', 'Please enter resolution and response content:'),
        (r'Please enter拒绝原因：', 'Please enter rejection reason:'),
        (r'申诉报告Export功能开发Medium\.\.\.', 'Appeal report export feature in development...'),
        (r'申诉 #(\d+) 已开始审核', r'Appeal #\1 review started'),
        (r'申诉 #(\d+) Resolved', r'Appeal #\1 Resolved'),
        (r'申诉 #(\d+) Rejected', r'Appeal #\1 Rejected'),
        
        # Common remaining Chinese characters
        (r'中等 \((\d+)%\)', r'Medium (\1%)'),
        (r'置信度: (\d+)%', r'Confidence: \1%'),
        (r'回复时间: (.+) \| 处理人: (.+)', r'Response Time: \1 | Processed by: \2'),
        (r'申诉ID: (\d+) \| 用户: (.+) \| 提交时间: (.+)', r'Appeal ID: \1 | User: \2 | Submitted: \3'),
    ]
    
    for pattern, replacement in patterns:
        content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
    
    return content

def process_file(file_path):
    """Process a single file to fix Chinese text"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Apply mixed text fixes
        content = fix_mixed_text(content)
        
        # Check if any Chinese characters remain
        chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
        chinese_matches = chinese_pattern.findall(content)
        
        if chinese_matches:
            print(f"⚠️  Still has Chinese characters in {file_path}: {set(chinese_matches)}")
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed: {file_path}")
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return False

def main():
    """Main function"""
    print("🔄 Final Chinese text cleanup...")
    
    frontend_dir = "frontend/src"
    if not os.path.exists(frontend_dir):
        print(f"❌ Frontend directory not found: {frontend_dir}")
        return False
    
    updated_files = 0
    total_files = 0
    files_with_chinese = []
    
    # Process all Vue, TypeScript, and JavaScript files
    for root, dirs, files in os.walk(frontend_dir):
        for file in files:
            if file.endswith(('.vue', '.ts', '.js')):
                file_path = os.path.join(root, file)
                total_files += 1
                
                if process_file(file_path):
                    updated_files += 1
                
                # Check if file still has Chinese characters
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
                    if chinese_pattern.search(content):
                        files_with_chinese.append(file_path)
                except:
                    pass
    
    print(f"\n📊 Final Summary:")
    print(f"   Total files processed: {total_files}")
    print(f"   Files updated: {updated_files}")
    print(f"   Files with remaining Chinese: {len(files_with_chinese)}")
    
    if files_with_chinese:
        print(f"\n⚠️  Files still containing Chinese characters:")
        for file_path in files_with_chinese[:10]:  # Show first 10
            print(f"   - {file_path}")
        if len(files_with_chinese) > 10:
            print(f"   ... and {len(files_with_chinese) - 10} more")
    else:
        print(f"\n✅ All Chinese text has been successfully removed!")
    
    return len(files_with_chinese) == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
