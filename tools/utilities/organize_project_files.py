#!/usr/bin/env python3
"""
Project File Organization Script
Automatically organizes loose utility files into appropriate tools subdirectories
"""

import os
import shutil
import glob
from pathlib import Path

def organize_project_files():
    """Organize loose project files into tools directory structure"""
    
    print("🛠️ Project File Organization Script")
    print("=" * 60)
    
    # Define project root (assuming script is in tools/utilities/)
    project_root = Path(__file__).parent.parent.parent
    tools_dir = project_root / "tools"
    
    print(f"📁 Project root: {project_root}")
    print(f"🔧 Tools directory: {tools_dir}")
    
    # Define file patterns and their target directories
    file_patterns = {
        "database-fixes": [
            "*create_*.py",
            "*database_*.py", 
            "*db_*.py",
            "*migration*.py",
            "*schema*.py"
        ],
        "testing": [
            "*test_*.py",
            "*testing_*.py",
            "*verify_*.py",
            "*check_*.py"
        ],
        "authentication": [
            "*auth_*.py",
            "*login_*.py", 
            "*user_*.py",
            "*password_*.py"
        ],
        "utilities": [
            "*fix_*.py",
            "*repair_*.py",
            "*clean_*.py",
            "*organize_*.py",
            "*utility_*.py",
            "*tool_*.py"
        ],
        "frontend-fixes": [
            "*frontend_*.py",
            "*ui_*.py",
            "*translate_*.py",
            "*chinese_*.py"
        ],
        "server-config": [
            "*server_*.py",
            "*config_*.py",
            "*host_*.py",
            "*cors_*.py"
        ]
    }
    
    # Scan project root for loose files
    loose_files = []
    for pattern_group, patterns in file_patterns.items():
        for pattern in patterns:
            matches = list(project_root.glob(pattern))
            for match in matches:
                if match.is_file() and match.suffix == '.py':
                    loose_files.append((match, pattern_group))
    
    if not loose_files:
        print("✅ No loose files found - project is already organized!")
        return True
    
    print(f"\n📋 Found {len(loose_files)} loose files to organize:")
    
    # Display files to be moved
    for file_path, target_dir in loose_files:
        print(f"   📄 {file_path.name} → tools/{target_dir}/")
    
    # Ask for confirmation
    response = input(f"\n❓ Proceed with organizing these files? (y/N): ").strip().lower()
    if response != 'y':
        print("❌ Organization cancelled by user")
        return False
    
    # Create target directories if they don't exist
    moved_count = 0
    error_count = 0
    
    for file_path, target_dir in loose_files:
        target_path = tools_dir / target_dir
        target_path.mkdir(parents=True, exist_ok=True)
        
        destination = target_path / file_path.name
        
        try:
            # Check if destination already exists
            if destination.exists():
                print(f"   ⚠️ {file_path.name} already exists in {target_dir}/, skipping")
                continue
            
            # Move the file
            shutil.move(str(file_path), str(destination))
            print(f"   ✅ Moved {file_path.name} → tools/{target_dir}/")
            moved_count += 1
            
        except Exception as e:
            print(f"   ❌ Error moving {file_path.name}: {e}")
            error_count += 1
    
    # Summary
    print(f"\n📊 Organization Summary:")
    print(f"   Files moved: {moved_count}")
    print(f"   Errors: {error_count}")
    print(f"   Total processed: {len(loose_files)}")
    
    if moved_count > 0:
        print(f"\n🎉 Project organization completed successfully!")
        print(f"💡 All development tools are now organized in the tools/ directory")
    
    return error_count == 0

def verify_tools_structure():
    """Verify that tools directory has proper structure"""
    
    print(f"\n🔍 Verifying tools directory structure...")
    
    project_root = Path(__file__).parent.parent.parent
    tools_dir = project_root / "tools"
    
    expected_dirs = [
        "testing",
        "authentication", 
        "database-fixes",
        "server-config",
        "frontend-fixes",
        "utilities",
        "documentation"
    ]
    
    missing_dirs = []
    existing_dirs = []
    
    for dir_name in expected_dirs:
        dir_path = tools_dir / dir_name
        if dir_path.exists() and dir_path.is_dir():
            existing_dirs.append(dir_name)
        else:
            missing_dirs.append(dir_name)
    
    print(f"   ✅ Existing directories: {len(existing_dirs)}")
    for dir_name in existing_dirs:
        file_count = len(list((tools_dir / dir_name).glob("*.py")))
        print(f"      📁 {dir_name}/ ({file_count} Python files)")
    
    if missing_dirs:
        print(f"   ⚠️ Missing directories: {len(missing_dirs)}")
        for dir_name in missing_dirs:
            print(f"      📁 {dir_name}/ (missing)")
            
        # Create missing directories
        response = input(f"\n❓ Create missing directories? (y/N): ").strip().lower()
        if response == 'y':
            for dir_name in missing_dirs:
                dir_path = tools_dir / dir_name
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"   ✅ Created {dir_name}/")
    
    return len(missing_dirs) == 0

def main():
    """Main execution function"""
    
    try:
        # Step 1: Verify tools structure
        structure_ok = verify_tools_structure()
        
        # Step 2: Organize loose files
        organization_ok = organize_project_files()
        
        # Final status
        if structure_ok and organization_ok:
            print(f"\n🎯 Project organization completed successfully!")
            print(f"📋 All development tools are properly organized")
            print(f"🔧 Tools directory structure is complete")
            return True
        else:
            print(f"\n⚠️ Project organization completed with some issues")
            return False
            
    except Exception as e:
        print(f"\n❌ Error during project organization: {e}")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
