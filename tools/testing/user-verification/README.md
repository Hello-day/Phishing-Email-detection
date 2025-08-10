# 🔐 User Verification Testing Suite

## **Test User Accounts & Authentication Verification**

This directory contains comprehensive testing scripts for verifying user authentication, role-based access control, and user functionality across all created test accounts.

---

## 📋 **Test Accounts Coverage**

### **Administrative Accounts**
- ✅ `superadmin@security-center.com` (super_admin role)
- ✅ `admin@security-center.com` (admin role)

### **Security Team Accounts**  
- ✅ `analyst@security-center.com` (security_analyst role)

### **Standard User Accounts**
- ✅ `user1@example.com` (user role)
- ✅ `user2@example.com` (user role)

### **Test Accounts**
- ✅ `inactiveuser@example.com` (inactive user)

---

## 🧪 **Testing Scripts**

### **`test_corrected_users.py`**
**Primary user authentication and basic functionality testing**

**Features:**
- Login verification for all 6 test accounts
- JWT token generation and validation
- User profile access testing
- Role-based permission verification
- Email analysis functionality testing

**Test Flow:**
1. Server health check
2. Login attempt for each user account
3. Profile access verification
4. Email analysis capability testing
5. Comprehensive results reporting

**Expected Results:**
- All active accounts should login successfully
- Inactive account should be properly restricted
- Role-appropriate permissions should be enforced
- Email analysis should work for authorized users

### **`test_user_functionality.py`**
**Advanced user workflow and interaction testing**

**Features:**
- End-to-end user workflows
- Email analysis submission and processing
- Appeal submission functionality
- Admin-user interaction testing
- Role-based dashboard access verification

**Test Scenarios:**
- User submits email for analysis
- User receives analysis results with explanations
- User submits appeal for analysis result
- Admin processes user appeals
- Security analyst reviews threat patterns

---

## 🚀 **Quick Start**

### **Prerequisites**
```bash
# Ensure backend server is running
cd ../../backend
python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0
```

### **Run Tests**
```bash
# Basic authentication testing
python test_corrected_users.py

# Advanced functionality testing  
python test_user_functionality.py
```

---

## 📊 **Test Results Interpretation**

### **Success Metrics**
- **Login Success Rate:** Should be 83% (5/6 accounts, excluding inactive)
- **Profile Access:** 100% for active accounts
- **Email Analysis:** 100% for user and admin roles
- **Role Enforcement:** Proper permission boundaries

### **Expected Outputs**
```
🔐 Testing User Login Functionality...
✅ Super Administrator: Login successful
✅ System Administrator: Login successful  
✅ Security Analyst: Login successful
✅ Regular User #1: Login successful
✅ Regular User #2: Login successful
⚠️ Inactive User: Access correctly denied

📊 Overall Success Rate: 83.3%
🎉 Status: EXCELLENT - System is working well!
```

---

## 🔧 **Troubleshooting**

### **Common Issues**
- **"Invalid host header":** Server configuration issue
- **"Authentication failed":** Check user credentials in database
- **"Connection refused":** Backend server not running
- **"Permission denied":** Role-based access working correctly

### **Debug Commands**
```bash
# Check user accounts in database
sqlite3 ../../backend/security_center.db "SELECT email, role, is_active FROM users;"

# Verify server is running
curl http://localhost:8000/docs
```

---

**Last Updated:** August 3, 2025  
**Test Coverage:** User Authentication & Role Verification  
**Status:** ✅ Production Ready
