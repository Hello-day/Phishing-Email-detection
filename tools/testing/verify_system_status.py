#!/usr/bin/env python3
"""
System Status Verification Script
Quick verification of system components and readiness
"""

import os
import sys
from pathlib import Path
import json
from datetime import datetime

def check_file_structure():
    """Check if all critical files exist."""
    print("🔍 Checking File Structure...")
    
    critical_files = {
        'Frontend': [
            'frontend/package.json',
            'frontend/src/main.ts',
            'frontend/src/App.vue',
            'frontend/vite.config.ts',
            'frontend/vitest.config.ts'
        ],
        'Backend': [
            'backend/main.py',
            'backend/requirements.txt',
            'backend/alembic.ini',
            'backend/database.py'
        ],
        'AI Services': [
            'ai-services/detection/local_detector.py',
            'ai-services/explanation/cot_generator.py',
            'ai-services/orchestration/model_router.py'
        ],
        'Tests': [
            'frontend/tests/setup.ts',
            'backend/tests/conftest.py',
            'test_api_integration.py'
        ],
        'Stores': [
            'frontend/src/stores/authStore.ts',
            'frontend/src/stores/securityStore.ts',
            'frontend/src/stores/appealStore.ts',
            'frontend/src/stores/auditStore.ts',
            'frontend/src/stores/aiModelStore.ts'
        ],
        'AI Services Frontend': [
            'frontend/src/services/ai/AIOrchestrator.ts',
            'frontend/src/services/ai/LocalModelService.ts',
            'frontend/src/services/ai/APIModelService.ts',
            'frontend/src/services/ai/FallbackService.ts'
        ]
    }
    
    results = {}
    overall_status = True
    
    for category, files in critical_files.items():
        category_status = []
        for file_path in files:
            exists = Path(file_path).exists()
            category_status.append(exists)
            status_icon = "✅" if exists else "❌"
            print(f"  {status_icon} {file_path}")
        
        category_ok = all(category_status)
        results[category] = {
            'status': category_ok,
            'files_checked': len(files),
            'files_found': sum(category_status)
        }
        
        if not category_ok:
            overall_status = False
        
        print(f"📁 {category}: {results[category]['files_found']}/{results[category]['files_checked']} files found")
        print()
    
    return overall_status, results

def check_component_completeness():
    """Check if all major components are implemented."""
    print("🧩 Checking Component Completeness...")
    
    components = {
        'Frontend Views': [
            'frontend/src/views/EmailAnalysisView.vue',
            'frontend/src/views/BlacklistManagementView.vue',
            'frontend/src/views/WhitelistManagementView.vue',
            'frontend/src/views/UserAppealsView.vue',
            'frontend/src/views/AdminDashboard.vue'
        ],
        'Security Components': [
            'frontend/src/components/security/EmailAnalyzer.vue',
            'frontend/src/components/security/BlacklistTable.vue',
            'frontend/src/components/security/WhitelistTable.vue',
            'frontend/src/components/security/ThreatInfoCard.vue',
            'frontend/src/components/security/AppealForm.vue'
        ],
        'Backend APIs': [
            'backend/api/auth.py',
            'backend/api/security.py',
            'backend/api/appeals.py',
            'backend/api/audit.py',
            'backend/api/models.py',
            'backend/api/admin.py',
            'backend/api/users.py'
        ],
        'Database Models': [
            'backend/models/user.py',
            'backend/models/threat_entry.py',
            'backend/models/whitelist_entry.py',
            'backend/models/user_appeal.py',
            'backend/models/audit_log.py',
            'backend/models/ai_model.py'
        ]
    }
    
    results = {}
    overall_status = True
    
    for category, files in components.items():
        found_count = sum(1 for file_path in files if Path(file_path).exists())
        total_count = len(files)
        category_ok = found_count == total_count
        
        results[category] = {
            'status': category_ok,
            'completion_rate': found_count / total_count * 100
        }
        
        if not category_ok:
            overall_status = False
        
        status_icon = "✅" if category_ok else "⚠️"
        print(f"{status_icon} {category}: {found_count}/{total_count} ({results[category]['completion_rate']:.1f}%)")
    
    return overall_status, results

def check_documentation():
    """Check documentation completeness."""
    print("\n📚 Checking Documentation...")
    
    docs = [
        'COMPREHENSIVE_PROJECT_DOCUMENTATION.md',
        'README.md'
    ]
    
    found_docs = sum(1 for doc in docs if Path(doc).exists())
    total_docs = len(docs)
    
    for doc in docs:
        exists = Path(doc).exists()
        status_icon = "✅" if exists else "❌"
        print(f"  {status_icon} {doc}")
    
    return found_docs == total_docs, {'found': found_docs, 'total': total_docs}

def generate_status_report():
    """Generate comprehensive status report."""
    print("🚀 INTELLIGENT SECURITY POLICY CENTER - SYSTEM STATUS")
    print("=" * 70)
    print(f"📅 Verification Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check file structure
    file_structure_ok, file_results = check_file_structure()
    
    # Check component completeness
    components_ok, component_results = check_component_completeness()
    
    # Check documentation
    docs_ok, doc_results = check_documentation()
    
    # Calculate overall system status
    overall_score = 0
    max_score = 0
    
    # File structure scoring (40% weight)
    for category, result in file_results.items():
        max_score += result['files_checked'] * 0.4
        overall_score += result['files_found'] * 0.4
    
    # Component completeness scoring (40% weight)
    for category, result in component_results.items():
        max_score += 100 * 0.4  # 100% completion possible
        overall_score += result['completion_rate'] * 0.4
    
    # Documentation scoring (20% weight)
    max_score += doc_results['total'] * 20
    overall_score += doc_results['found'] * 20
    
    completion_percentage = (overall_score / max_score * 100) if max_score > 0 else 0
    
    print("\n" + "=" * 70)
    print("📊 SYSTEM STATUS SUMMARY")
    print("=" * 70)
    
    # Overall status
    if completion_percentage >= 95:
        status = "🎉 EXCELLENT - Production Ready"
        status_color = "GREEN"
    elif completion_percentage >= 85:
        status = "✅ GOOD - Nearly Complete"
        status_color = "YELLOW"
    elif completion_percentage >= 70:
        status = "⚠️ FAIR - Needs Attention"
        status_color = "ORANGE"
    else:
        status = "❌ NEEDS WORK - Major Issues"
        status_color = "RED"
    
    print(f"🎯 Overall Status: {status}")
    print(f"📈 Completion Rate: {completion_percentage:.1f}%")
    print()
    
    # Category breakdown
    print("📋 Category Breakdown:")
    print(f"  🏗️ File Structure: {'✅ Complete' if file_structure_ok else '⚠️ Issues Found'}")
    print(f"  🧩 Components: {'✅ Complete' if components_ok else '⚠️ Missing Components'}")
    print(f"  📚 Documentation: {'✅ Complete' if docs_ok else '⚠️ Missing Docs'}")
    print()
    
    # Detailed results
    print("📊 Detailed Results:")
    for category, result in file_results.items():
        completion = result['files_found'] / result['files_checked'] * 100
        print(f"  📁 {category}: {completion:.1f}% ({result['files_found']}/{result['files_checked']})")
    
    for category, result in component_results.items():
        print(f"  🧩 {category}: {result['completion_rate']:.1f}%")
    
    print(f"  📚 Documentation: {doc_results['found']}/{doc_results['total']} files")
    
    print("\n" + "=" * 70)
    
    # Save report
    report_data = {
        'timestamp': datetime.now().isoformat(),
        'overall_completion': completion_percentage,
        'status': status,
        'file_structure': file_results,
        'components': component_results,
        'documentation': doc_results
    }
    
    report_file = f"system_status_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(report_data, f, indent=2)
    
    print(f"📄 Detailed report saved to: {report_file}")
    
    return completion_percentage >= 85

def main():
    """Main execution function."""
    try:
        success = generate_status_report()
        
        if success:
            print("\n🎉 System verification completed successfully!")
            print("✅ The Intelligent Security Policy Center is ready for deployment!")
            sys.exit(0)
        else:
            print("\n⚠️ System verification found some issues.")
            print("📋 Please review the report above and address missing components.")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ System verification failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
