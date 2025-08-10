# Database Management Tools

This directory contains scripts for database initialization, user management, and data operations.

## Database Creation Scripts
- `create_database_and_users.py` - Complete database and user account creation
- `create_tables_manually.py` - Manual database table creation
- `create_test_users.py` - Test user account creation

## Usage

### Initialize Complete Database
```bash
# Create database with all tables and test users
python tools/database-management/create_database_and_users.py
```

### Create Test Users Only
```bash
# Create test user accounts in existing database
python tools/database-management/create_test_users.py
```

### Manual Table Creation
```bash
# Manually create database tables
python tools/database-management/create_tables_manually.py
```

## Created User Accounts

The scripts create the following test accounts:

| Role | Email | Password | Status |
|------|-------|----------|--------|
| Super Admin | superadmin@security-center.com | superadmin123 | Active |
| Admin | admin@security-center.com | admin123 | Active |
| Security Analyst | analyst@security-center.com | analyst123 | Active |
| User | user1@example.com | user123 | Active |
| User | user2@example.com | user123 | Active |
| Inactive User | inactiveuser@example.com | inactive123 | Inactive |

## Database Location

- **Production Database**: `backend/security_center.db`
- **Backup Location**: Automatically created during initialization

## Requirements

- Python 3.11+
- SQLAlchemy
- Backend models imported correctly
- Write permissions to backend directory
