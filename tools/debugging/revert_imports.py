#!/usr/bin/env python3
"""
Revert Backend Imports to Absolute
Reverts all relative imports back to absolute imports
"""

import os
import re

def revert_imports_in_file(file_path):
    """Revert imports in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Revert relative imports back to absolute
        content = re.sub(r'from \.\.core\.', 'from core.', content)
        content = re.sub(r'from \.\.models\.', 'from models.', content)
        content = re.sub(r'from \.\.api\.', 'from api.', content)
        content = re.sub(r'from \.\.auth\.', 'from auth.', content)
        content = re.sub(r'from \.\.services\.', 'from services.', content)
        content = re.sub(r'from \. import', 'from api import', content)
        
        # Write back if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Reverted imports in: {file_path}")
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Error reverting {file_path}: {e}")
        return False

def main():
    """Main function to revert all backend imports"""
    print("🔄 Reverting backend imports to absolute...")
    
    backend_dir = "backend"
    if not os.path.exists(backend_dir):
        print(f"❌ Backend directory not found: {backend_dir}")
        return False
    
    reverted_files = 0
    total_files = 0
    
    # Process all Python files in backend
    for root, dirs, files in os.walk(backend_dir):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                total_files += 1
                
                if revert_imports_in_file(file_path):
                    reverted_files += 1
    
    print(f"\n📊 Summary:")
    print(f"   Total files processed: {total_files}")
    print(f"   Files with reverted imports: {reverted_files}")
    
    return True

if __name__ == "__main__":
    main()
