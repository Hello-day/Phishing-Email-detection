#!/usr/bin/env python3
"""
Fix Backend Import Issues
Updates all backend imports to use relative imports
"""

import os
import re

def fix_imports_in_file(file_path):
    """Fix imports in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Fix backend.core imports
        content = re.sub(r'from backend\.core\.', 'from ..core.', content)
        content = re.sub(r'from backend\.models\.', 'from ..models.', content)
        content = re.sub(r'from backend\.api\.', 'from ..api.', content)
        content = re.sub(r'from backend\.auth\.', 'from ..auth.', content)
        content = re.sub(r'from backend\.services\.', 'from ..services.', content)
        
        # For files in the same directory
        if '/api/' in file_path:
            content = re.sub(r'from backend\.api import', 'from . import', content)
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed imports in: {file_path}")
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Error fixing {file_path}: {e}")
        return False

def main():
    """Main function to fix all backend imports"""
    print("🔧 Fixing backend import issues...")
    
    backend_dir = "backend"
    if not os.path.exists(backend_dir):
        print(f"❌ Backend directory not found: {backend_dir}")
        return False
    
    fixed_files = 0
    total_files = 0
    
    # Process all Python files in backend
    for root, dirs, files in os.walk(backend_dir):
        for file in files:
            if file.endswith('.py') and file != '__init__.py':
                file_path = os.path.join(root, file)
                total_files += 1
                
                if fix_imports_in_file(file_path):
                    fixed_files += 1
    
    print(f"\n📊 Summary:")
    print(f"   Total files processed: {total_files}")
    print(f"   Files with fixed imports: {fixed_files}")
    
    return True

if __name__ == "__main__":
    main()
