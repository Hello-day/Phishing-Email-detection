#!/usr/bin/env python3
"""
Restore Vue File Formatting
Fixes the formatting issues caused by aggressive Chinese text cleanup
"""

import os
import re

def restore_vue_formatting(file_path):
    """Restore proper Vue file formatting"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # If the file is all on one line, we need to restore formatting
        if '\n' not in content or content.count('\n') < 10:
            print(f"Restoring formatting for: {file_path}")
            
            # Add line breaks after common Vue/HTML patterns
            content = re.sub(r'(<template>)', r'\1\n', content)
            content = re.sub(r'(</template>)', r'\n\1', content)
            content = re.sub(r'(<script[^>]*>)', r'\1\n', content)
            content = re.sub(r'(</script>)', r'\n\1', content)
            content = re.sub(r'(<style[^>]*>)', r'\1\n', content)
            content = re.sub(r'(</style>)', r'\n\1', content)
            
            # Add line breaks after HTML tags
            content = re.sub(r'(>)(\s*)(<)', r'\1\n\2\3', content)
            content = re.sub(r'(>)([^<\n]+)(<)', r'\1\n\2\n\3', content)
            
            # Add line breaks after Vue directives and attributes
            content = re.sub(r'(\s+v-[^=]+="[^"]*")', r'\n\1', content)
            content = re.sub(r'(\s+@[^=]+="[^"]*")', r'\n\1', content)
            content = re.sub(r'(\s+:[^=]+="[^"]*")', r'\n\1', content)
            content = re.sub(r'(\s+class="[^"]*")', r'\n\1', content)
            
            # Add line breaks in JavaScript/TypeScript
            content = re.sub(r'(\{)', r'\1\n', content)
            content = re.sub(r'(\})', r'\n\1', content)
            content = re.sub(r'(;)(\s*)([a-zA-Z])', r'\1\n\2\3', content)
            content = re.sub(r'(import\s+[^;]+;)', r'\1\n', content)
            content = re.sub(r'(const\s+[^=]+=)', r'\n\1', content)
            content = re.sub(r'(function\s+[^{]+\{)', r'\n\1\n', content)
            
            # Clean up excessive line breaks
            content = re.sub(r'\n\s*\n\s*\n', r'\n\n', content)
            content = re.sub(r'^\s*\n', '', content)
            
            # Write the formatted content back
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        else:
            print(f"File already properly formatted: {file_path}")
            return False
            
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    print("🔧 Restoring Vue File Formatting")
    print("=" * 35)
    
    # Files that need formatting restoration
    vue_files = []
    
    # Find all Vue files
    for root, dirs, files in os.walk('src'):
        for file in files:
            if file.endswith('.vue'):
                vue_files.append(os.path.join(root, file))
    
    print(f"Found {len(vue_files)} Vue files")
    
    restored_count = 0
    for file_path in vue_files:
        if restore_vue_formatting(file_path):
            restored_count += 1
    
    print(f"\n🎉 Restored formatting for {restored_count} files")
    
    if restored_count > 0:
        print("\n⚠️ Note: Manual review may be needed for complex components")
        print("The automatic formatting is basic and may need refinement")

if __name__ == "__main__":
    main()
