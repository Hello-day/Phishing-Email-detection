# 🌐 API Testing Suite

## **Backend API Endpoint Testing & Validation**

This directory contains testing scripts for verifying backend API functionality, endpoint connectivity, and response validation.

---

## 🧪 **Testing Scripts**

### **`simple_test.py`**
**Basic API connectivity and endpoint testing**

**Purpose:**
- Verify server is running and responding
- Test basic endpoint connectivity
- Validate authentication endpoints
- Check response formats and status codes

**Test Coverage:**
- `GET /` - Root endpoint
- `GET /docs` - API documentation endpoint
- `GET /api/v1/` - API root
- `POST /api/v1/auth/login` - Authentication endpoint

**Features:**
- Server health verification
- Response status code validation
- Response header inspection
- Authentication flow testing
- Error handling verification

---

## 🚀 **Quick Start**

### **Prerequisites**
```bash
# Ensure backend server is running
cd ../../backend
python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0
```

### **Run API Tests**
```bash
python simple_test.py
```

---

## 📊 **Expected Test Results**

### **Successful Output Example**
```
🔄 Testing basic API connectivity...

📡 Testing: http://localhost:8000/
   Status: 200
   Headers: {'content-type': 'application/json', 'server': 'uvicorn'}
   Response: {"message": "Intelligent Security Policy Center API"}

📡 Testing: http://localhost:8000/docs
   Status: 200
   Headers: {'content-type': 'text/html', 'server': 'uvicorn'}
   Response: <!DOCTYPE html>...

🔐 Testing login endpoint...
   URL: http://localhost:8000/api/v1/auth/login
   Status: 200
   Response: {"access_token": "...", "token_type": "bearer", "user": {...}}
```

### **Success Indicators**
- ✅ Server responds to all endpoints
- ✅ Status codes are appropriate (200, 401, 422)
- ✅ Response headers include server information
- ✅ Authentication endpoint returns JWT tokens
- ✅ Error responses are properly formatted

---

## 🔧 **API Endpoint Reference**

### **Core Endpoints**
| Endpoint | Method | Purpose | Expected Status |
|----------|--------|---------|-----------------|
| `/` | GET | Root API info | 200 |
| `/docs` | GET | API documentation | 200 |
| `/api/v1/` | GET | API version info | 200 |
| `/api/v1/auth/login` | POST | User authentication | 200/401 |

### **Authentication Testing**
- **Valid Credentials:** Returns JWT token and user info
- **Invalid Credentials:** Returns 401 Unauthorized
- **Missing Fields:** Returns 422 Validation Error
- **Token Validation:** Subsequent requests with token succeed

---

## 🛠️ **Troubleshooting**

### **Common Issues & Solutions**

#### **"Invalid host header" Error**
```
Status: 400
Response: Invalid host header
```
**Solution:** Server host validation configuration needs adjustment

#### **"Connection refused" Error**
```
Error: Connection refused
```
**Solution:** Backend server is not running
```bash
cd ../../backend
python -m uvicorn main:app --reload --port 8000 --host 0.0.0.0
```

#### **"404 Not Found" Error**
```
Status: 404
Response: Not Found
```
**Solution:** Check endpoint URLs and API routing configuration

### **Debug Commands**
```bash
# Check if server is running
netstat -an | findstr :8000

# Test server directly
curl http://localhost:8000/docs

# Check server logs
# (View terminal where uvicorn is running)
```

---

## 📈 **Extending API Tests**

### **Adding New Endpoint Tests**
1. Add endpoint URL to the `endpoints` list
2. Define expected status codes
3. Add response validation logic
4. Update documentation

### **Advanced Testing Features**
- Request payload validation
- Response schema verification
- Performance timing measurements
- Error condition testing
- Authentication token lifecycle testing

### **Example Test Addition**
```python
# Test user profile endpoint
def test_user_profile(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    return response.status_code == 200
```

---

## 📋 **Test Checklist**

### **Before Running Tests**
- [ ] Backend server is running on port 8000
- [ ] Database is initialized with test users
- [ ] Network connectivity is available
- [ ] Python requests library is installed

### **After Running Tests**
- [ ] All endpoints return expected status codes
- [ ] Authentication flow works correctly
- [ ] Error responses are properly formatted
- [ ] Server logs show no critical errors

---

**Last Updated:** August 3, 2025  
**Test Coverage:** Backend API Endpoints  
**Status:** ✅ Ready for Testing
