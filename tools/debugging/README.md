# Debugging and Fix Tools

This directory contains scripts for debugging issues and applying fixes to the system.

## Chinese Text Fixes
- `complete_chinese_fix.py` - Comprehensive Chinese text removal from all files
- `fix_chinese_text.py` - Targeted Chinese text replacement

## Authentication Fixes
- `fix_login_issue.py` - Login functionality debugging and fixes
- `fix_user_passwords.py` - User password reset and correction
- `quick_login_fix.py` - Quick authentication issue resolution

## Backend Fixes
- `fix_backend_imports.py` - Backend import path corrections
- `revert_imports.py` - Revert import changes if needed

## Usage

### Fix Chinese Text Issues
```bash
# Remove all Chinese text from the project
python tools/debugging/complete_chinese_fix.py

# Fix specific Chinese text issues
python tools/debugging/fix_chinese_text.py
```

### Fix Authentication Issues
```bash
# Debug and fix login problems
python tools/debugging/fix_login_issue.py

# Reset user passwords
python tools/debugging/fix_user_passwords.py

# Quick login fix
python tools/debugging/quick_login_fix.py
```

### Fix Backend Issues
```bash
# Fix import path issues
python tools/debugging/fix_backend_imports.py

# Revert import changes
python tools/debugging/revert_imports.py
```

## Safety Notes

- **Always backup your database** before running fix scripts
- Test fixes in development environment first
- Some scripts may modify multiple files - review changes carefully
- Use version control to track changes made by fix scripts

## Common Issues Fixed

1. **Chinese Text in UI**: Replaced with English equivalents
2. **Login Authentication**: Database path mismatches, password hashing issues
3. **Import Errors**: Backend module import path corrections
4. **User Account Issues**: Password resets, account activation

## Requirements

- Python 3.11+
- Access to project files
- Backup of important data before running fixes
