# Testing Tools

This directory contains all testing and verification scripts for the Intelligent Security Policy Center.

## Database Testing
- `check_db.py` - Basic database connectivity and structure verification
- `debug_database.py` - Comprehensive database debugging and user account verification

## API Testing
- `debug_api.py` - API endpoint testing and debugging
- `test_api.py` - Core API functionality tests
- `test_api_endpoints.py` - Comprehensive API endpoint testing
- `test_api_integration.py` - Integration testing between frontend and backend
- `test_http_direct.py` - Direct HTTP request testing

## Authentication Testing
- `test_login_api.py` - Login API endpoint testing
- `test_password_verification.py` - Password hashing and verification testing
- `test_corrected_users.py` - User account correction verification
- `test_user_functionality.py` - Complete user functionality testing

## Email Analysis Testing
- `phishing_detection_test.py` - Phishing email detection testing
- `test_email_analysis.py` - Email analysis functionality testing
- `test_email_detection_direct.py` - Direct email detection testing

## System Testing
- `run_comprehensive_tests.py` - Complete system test suite
- `simple_test.py` - Basic system functionality test
- `verify_system_status.py` - System status verification and health check

## Usage

### Run Individual Tests
```bash
# Test database connectivity
python tools/testing/check_db.py

# Test login functionality
python tools/testing/test_login_api.py

# Test email detection
python tools/testing/phishing_detection_test.py
```

### Run Comprehensive Tests
```bash
# Run all system tests
python tools/testing/run_comprehensive_tests.py

# Verify system status
python tools/testing/verify_system_status.py
```

## Test Requirements

- Backend server must be running on port 8000
- Database must be initialized with test users
- AI models must be loaded and accessible
- Frontend server should be running for integration tests

## Test Data

Test data and sample emails are available in:
- `PHISHING_EMAIL_SAMPLES.md` (project root)
- `datasets/` directory (project root)
