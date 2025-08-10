#!/usr/bin/env python3
"""
Project Health Check Script
Comprehensive system status verification for Intelligent Security Policy Center
"""

import os
import sys
import sqlite3
import subprocess
import requests
from pathlib import Path
import importlib.util

def check_dependencies():
    """Check if all required Python dependencies are installed"""
    
    print("🔍 Checking Python Dependencies...")
    print("-" * 50)
    
    required_packages = {
        'aiosqlite': '0.21.0',
        'fastapi': '0.116.1', 
        'uvicorn': '0.35.0',
        'sqlalchemy': None,
        'bcrypt': None,
        'pydantic': None,
        'python-jose': None
    }
    
    missing_packages = []
    installed_packages = {}
    
    for package in required_packages:
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'show', package], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                # Extract version from pip show output
                for line in result.stdout.split('\n'):
                    if line.startswith('Version:'):
                        version = line.split(':', 1)[1].strip()
                        installed_packages[package] = version
                        break
            else:
                missing_packages.append(package)
        except Exception as e:
            missing_packages.append(package)
    
    # Display results
    for package, expected_version in required_packages.items():
        if package in installed_packages:
            version = installed_packages[package]
            status = "✅"
            if expected_version and version != expected_version:
                status = "⚠️"
            print(f"   {status} {package}: {version}")
        else:
            print(f"   ❌ {package}: NOT INSTALLED")
    
    if missing_packages:
        print(f"\n💡 Install missing packages:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    print(f"\n✅ All dependencies are installed!")
    return True

def check_database():
    """Check database status and user accounts"""
    
    print(f"\n🗄️ Checking Database Status...")
    print("-" * 50)
    
    project_root = Path(__file__).parent.parent.parent
    db_path = project_root / "backend" / "security_center.db"
    
    if not db_path.exists():
        print(f"   ❌ Database file not found: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        
        expected_tables = [
            'users', 'user_sessions', 'threat_entries', 'whitelist_entries',
            'email_analyses', 'user_appeals', 'audit_logs', 'audit_log_summaries',
            'security_events', 'ai_model_configs', 'model_performance_metrics',
            'model_deployments'
        ]
        
        missing_tables = [t for t in expected_tables if t not in tables]
        
        print(f"   📊 Database tables: {len(tables)} found")
        if missing_tables:
            print(f"   ⚠️ Missing tables: {missing_tables}")
        else:
            print(f"   ✅ All expected tables present")
        
        # Check user accounts
        cursor.execute("SELECT email, role, is_active FROM users ORDER BY role, email;")
        users = cursor.fetchall()
        
        print(f"\n   👥 User accounts: {len(users)} found")
        for email, role, is_active in users:
            status = "✅" if is_active else "⚠️"
            print(f"      {status} {email} ({role})")
        
        conn.close()
        
        expected_user_count = 6
        if len(users) != expected_user_count:
            print(f"   ⚠️ Expected {expected_user_count} users, found {len(users)}")
            return False
        
        print(f"   ✅ Database status: HEALTHY")
        return True
        
    except Exception as e:
        print(f"   ❌ Database error: {e}")
        return False

def check_server_status():
    """Check if backend server is running"""
    
    print(f"\n🖥️ Checking Server Status...")
    print("-" * 50)
    
    server_urls = [
        "http://0.0.0.0:8000",
        "http://localhost:8000", 
        "http://127.0.0.1:8000"
    ]
    
    server_running = False
    
    for url in server_urls:
        try:
            response = requests.get(f"{url}/docs", timeout=5)
            if response.status_code in [200, 400]:  # 400 might be host header issue
                print(f"   ✅ Server responding at {url}")
                server_running = True
                break
        except requests.exceptions.RequestException:
            print(f"   ❌ No response from {url}")
    
    if not server_running:
        print(f"\n   💡 Start server with:")
        print(f"      cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload")
        return False
    
    return True

def check_project_structure():
    """Check project directory structure"""
    
    print(f"\n📁 Checking Project Structure...")
    print("-" * 50)
    
    project_root = Path(__file__).parent.parent.parent
    
    expected_structure = {
        "backend": ["main.py", "core", "api", "models"],
        "frontend": ["package.json", "src", "public"],
        "tools": ["README.md", "testing", "authentication", "utilities"],
        ".": ["STARTUP_GUIDE.md", "COMPREHENSIVE_PROJECT_DOCUMENTATION.md"]
    }
    
    structure_ok = True
    
    for dir_name, expected_items in expected_structure.items():
        if dir_name == ".":
            base_path = project_root
            print(f"   📁 Project root:")
        else:
            base_path = project_root / dir_name
            print(f"   📁 {dir_name}/:")
        
        if not base_path.exists():
            print(f"      ❌ Directory missing: {base_path}")
            structure_ok = False
            continue
        
        for item in expected_items:
            item_path = base_path / item
            if item_path.exists():
                print(f"      ✅ {item}")
            else:
                print(f"      ❌ {item} (missing)")
                structure_ok = False
    
    return structure_ok

def check_tools_organization():
    """Check tools directory organization"""
    
    print(f"\n🛠️ Checking Tools Organization...")
    print("-" * 50)
    
    project_root = Path(__file__).parent.parent.parent
    tools_dir = project_root / "tools"
    
    if not tools_dir.exists():
        print(f"   ❌ Tools directory not found")
        return False
    
    expected_subdirs = [
        "testing", "authentication", "database-fixes", 
        "server-config", "frontend-fixes", "utilities", "documentation"
    ]
    
    organization_score = 0
    
    for subdir in expected_subdirs:
        subdir_path = tools_dir / subdir
        if subdir_path.exists():
            file_count = len(list(subdir_path.glob("*.py")))
            print(f"   ✅ {subdir}/ ({file_count} files)")
            organization_score += 1
        else:
            print(f"   ⚠️ {subdir}/ (missing)")
    
    organization_percentage = (organization_score / len(expected_subdirs)) * 100
    print(f"\n   📊 Organization score: {organization_percentage:.1f}%")
    
    return organization_percentage >= 80

def main():
    """Main health check execution"""
    
    print("🏥 Intelligent Security Policy Center - Health Check")
    print("=" * 70)
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Database", check_database), 
        ("Project Structure", check_project_structure),
        ("Tools Organization", check_tools_organization),
        ("Server Status", check_server_status)
    ]
    
    results = {}
    
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print(f"   ❌ Error in {check_name} check: {e}")
            results[check_name] = False
    
    # Summary
    print(f"\n" + "=" * 70)
    print(f"📊 HEALTH CHECK SUMMARY")
    print(f"=" * 70)
    
    passed_checks = sum(1 for result in results.values() if result)
    total_checks = len(results)
    
    for check_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} {check_name}")
    
    health_percentage = (passed_checks / total_checks) * 100
    
    print(f"\n🎯 Overall Health: {health_percentage:.1f}% ({passed_checks}/{total_checks} checks passed)")
    
    if health_percentage >= 90:
        print(f"🎉 Status: EXCELLENT - System is ready for use!")
    elif health_percentage >= 75:
        print(f"✅ Status: GOOD - Minor issues to address")
    elif health_percentage >= 50:
        print(f"⚠️ Status: FAIR - Several issues need attention")
    else:
        print(f"❌ Status: POOR - Major issues require immediate attention")
    
    # Recommendations
    if not results.get("Server Status", True):
        print(f"\n💡 Quick Start:")
        print(f"   1. cd backend")
        print(f"   2. python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload")
    
    return health_percentage >= 75

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
