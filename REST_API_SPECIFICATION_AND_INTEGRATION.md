# REST API Specification and Integration Guide
**Intelligent Security Policy Center Platform**

**Document Version**: 1.0.0  
**Last Updated**: August 3, 2025  
**Target Audience**: Frontend Developers, API Consumers, Integration Engineers

---

## Table of Contents
1. [Complete API Endpoint Documentation](#complete-api-endpoint-documentation)
2. [Frontend-Backend Integration Patterns](#frontend-backend-integration-patterns)
3. [Database Schema and Technical Specifications](#database-schema-and-technical-specifications)
4. [Security and Deployment Considerations](#security-and-deployment-considerations)

---

## Complete API Endpoint Documentation

### 1.1 API Base Configuration

**Base URL**: `http://localhost:8000/api/v1`  
**Protocol**: HTTP/HTTPS  
**Content-Type**: `application/json`  
**Authentication**: Bearer JWT Token  
**API Documentation**: Available at `/docs` (OpenAPI/Swagger)

### 1.2 Authentication Endpoints (`/api/v1/auth/`)

#### 1.2.1 User Login

**Endpoint**: `POST /auth/login`  
**Description**: Authenticate user and receive JWT token  
**Authentication**: None required  

**Request Body**:
```json
{
  "username": "user@example.com",
  "password": "securepassword123"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "user123",
    "role": "user",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

**Error Responses**:
```json
// 401 Unauthorized
{
  "detail": "Incorrect email/username or password"
}

// 401 Unauthorized (Inactive Account)
{
  "detail": "Account is deactivated"
}
```

**Implementation Reference**: `backend/api/auth.py:115-169`

#### 1.2.2 User Registration

**Endpoint**: `POST /auth/register`  
**Description**: Register new user account  
**Authentication**: None required  

**Request Body**:
```json
{
  "email": "newuser@example.com",
  "username": "newuser123",
  "password": "securepassword123",
  "first_name": "Jane",
  "last_name": "Smith",
  "department": "IT Security"
}
```

**Response** (201 Created):
```json
{
  "message": "User registered successfully",
  "user_id": 5,
  "status": "pending_verification"
}
```

#### 1.2.3 Token Verification

**Endpoint**: `GET /auth/verify`  
**Description**: Verify current JWT token validity  
**Authentication**: Bearer Token required  

**Response** (200 OK):
```json
{
  "valid": true,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "role": "user"
  }
}
```

### 1.3 Email Analysis Endpoints (`/api/v1/analysis/`)

#### 1.3.1 Analyze Email

**Endpoint**: `POST /analysis/analyze`  
**Description**: Analyze email content for phishing threats using AI models  
**Authentication**: Bearer Token required  
**Timeout**: 30 seconds  

**Request Body**:
```json
{
  "email_content": "Subject: Urgent Account Verification\n\nDear Customer,\nYour account will be suspended unless you verify immediately...",
  "include_explanation": true,
  "explanation_type": "detailed",
  "store_result": true
}
```

**Response** (200 OK):
```json
{
  "analysis_id": 123,
  "is_phishing": true,
  "confidence": 0.92,
  "threat_level": "HIGH",
  "risk_level": "HIGH",
  "processing_time": 2.34,
  "keywords": ["urgent", "verify", "suspended", "click here"],
  "recommendations": [
    "Do not click any links in this email",
    "Verify sender through official channels",
    "Report this email to security team"
  ],
  "explanation": "This email exhibits multiple phishing indicators:\n\n1. **Urgency Tactics**: Uses urgent language to pressure immediate action...",
  "explanation_type": "detailed",
  "model_versions": {
    "detection_model": "Llama-Phishsense-1B",
    "explanation_model": "Llama-3.2-1B-Instruct"
  },
  "quality_score": 0.89,
  "strategy_used": "HYBRID",
  "timestamp": "2025-08-03T10:30:45Z"
}
```

**Error Responses**:
```json
// 400 Bad Request (Invalid Content)
{
  "detail": "Email content too short for analysis"
}

// 500 Internal Server Error (Service Unavailable)
{
  "detail": "Analysis service temporarily unavailable"
}
```

**Implementation Reference**: `backend/api/analysis.py:97-165`

#### 1.3.2 Get Analysis History

**Endpoint**: `GET /analysis/history`  
**Description**: Retrieve user's email analysis history  
**Authentication**: Bearer Token required  

**Query Parameters**:
- `page` (int, optional): Page number (default: 1)
- `limit` (int, optional): Items per page (default: 20, max: 100)
- `threat_level` (string, optional): Filter by threat level (LOW, MEDIUM, HIGH)

**Response** (200 OK):
```json
{
  "analyses": [
    {
      "id": 123,
      "analyzed_at": "2025-08-03T10:30:45Z",
      "is_phishing": true,
      "confidence": 0.92,
      "threat_level": "HIGH",
      "processing_time": 2.34
    }
  ],
  "total": 45,
  "page": 1,
  "limit": 20,
  "total_pages": 3
}
```

### 1.4 Security Management Endpoints (`/api/v1/security/`)

#### 1.4.1 Blacklist Management

**Get Blacklist Entries**:
```http
GET /security/blacklist?page=1&limit=20&search=example.com&threat_level=HIGH
```

**Response**:
```json
{
  "entries": [
    {
      "id": 1,
      "domain": "phishing-site.com",
      "ip_address": null,
      "threat_level": "HIGH",
      "attack_count": 15,
      "first_detected": "2025-07-15T09:20:30Z",
      "last_updated": "2025-08-03T10:30:45Z",
      "ai_analysis_summary": "Known phishing domain targeting financial institutions",
      "added_by": "Security Analyst"
    }
  ],
  "total": 234,
  "page": 1,
  "limit": 20
}
```

**Add Blacklist Entry**:
```http
POST /security/blacklist
```

**Request Body**:
```json
{
  "domain": "suspicious-domain.com",
  "threat_level": "MEDIUM",
  "reason": "Reported by multiple users for phishing attempts"
}
```

#### 1.4.2 Whitelist Management

**Get Whitelist Entries**:
```http
GET /security/whitelist?page=1&limit=20
```

**Add Whitelist Entry**:
```http
POST /security/whitelist
```

**Request Body**:
```json
{
  "domain": "trusted-bank.com",
  "reason": "Official banking domain verified by security team"
}
```

### 1.5 User Management Endpoints (`/api/v1/users/`)

#### 1.5.1 Get User Profile

**Endpoint**: `GET /users/profile`  
**Authentication**: Bearer Token required  

**Response** (200 OK):
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "user123",
  "first_name": "John",
  "last_name": "Doe",
  "role": "user",
  "status": "active",
  "department": "IT Security",
  "created_at": "2025-01-15T08:30:00Z",
  "last_login": "2025-08-03T09:15:30Z",
  "login_count": 47
}
```

#### 1.5.2 Update User Profile

**Endpoint**: `PUT /users/profile`  
**Authentication**: Bearer Token required  

**Request Body**:
```json
{
  "first_name": "John",
  "last_name": "Smith",
  "department": "Cybersecurity",
  "phone": "+1-555-0123"
}
```

### 1.6 Admin Endpoints (`/api/v1/admin/`)

#### 1.6.1 User Management (Admin Only)

**Get All Users**:
```http
GET /admin/users?page=1&limit=20&role=user&status=active
```

**Response**:
```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "username": "user123",
      "role": "user",
      "status": "active",
      "last_login": "2025-08-03T09:15:30Z",
      "created_at": "2025-01-15T08:30:00Z"
    }
  ],
  "total": 156,
  "page": 1,
  "limit": 20
}
```

**Create User**:
```http
POST /admin/users
```

**Request Body**:
```json
{
  "email": "newuser@company.com",
  "username": "newuser",
  "password": "temporarypassword123",
  "first_name": "Alice",
  "last_name": "Johnson",
  "role": "security_analyst",
  "department": "Security Operations"
}
```

#### 1.6.2 Audit Logs (Admin Only)

**Get Audit Logs**:
```http
GET /admin/audit-logs?page=1&limit=50&action=USER_LOGIN&start_date=2025-08-01&end_date=2025-08-03
```

**Response**:
```json
{
  "logs": [
    {
      "id": 1001,
      "action": "USER_LOGIN",
      "user_email": "user@example.com",
      "user_role": "user",
      "ip_address": "192.168.1.100",
      "description": "User logged in successfully",
      "result": "SUCCESS",
      "timestamp": "2025-08-03T09:15:30Z",
      "severity": "INFO"
    }
  ],
  "total": 2847,
  "page": 1,
  "limit": 50
}
```

### 1.7 AI Model Management Endpoints (`/api/v1/models/`)

#### 1.7.1 Model Status

**Get System Status**:
```http
GET /models/status
```

**Response**:
```json
{
  "system_status": "HEALTHY",
  "detection_model": {
    "name": "Llama-Phishsense-1B",
    "status": "ACTIVE",
    "version": "1.0.0",
    "last_health_check": "2025-08-03T10:25:00Z",
    "average_response_time": 0.15,
    "accuracy": 0.92
  },
  "explanation_model": {
    "name": "Llama-3.2-1B-Instruct",
    "status": "ACTIVE",
    "version": "1.0.0",
    "last_health_check": "2025-08-03T10:25:00Z",
    "average_response_time": 2.1,
    "quality_score": 0.89
  },
  "performance_metrics": {
    "total_analyses_today": 1247,
    "average_processing_time": 2.34,
    "success_rate": 0.998
  }
}
```

---

## Frontend-Backend Integration Patterns

### 2.1 API Client Configuration

#### 2.1.1 Base API Client Setup

**Implementation** (`frontend/src/services/ApiClient.ts`):

```typescript
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import { useAuthStore } from '@/stores/authStore'

class ApiClient {
  private client: AxiosInstance
  private baseURL: string

  constructor() {
    this.baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
    
    this.client = axios.create({
      baseURL: this.baseURL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors(): void {
    // Request interceptor for authentication
    this.client.interceptors.request.use(
      (config) => {
        const authStore = useAuthStore()
        if (authStore.token) {
          config.headers.Authorization = `Bearer ${authStore.token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        if (error.response?.status === 401) {
          const authStore = useAuthStore()
          await authStore.logout()
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Generic HTTP methods
  async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.get(url, config)
    return response.data
  }

  async post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.post(url, data, config)
    return response.data
  }

  async put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.put(url, data, config)
    return response.data
  }

  async delete<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.delete(url, config)
    return response.data
  }
}

export const apiClient = new ApiClient()
```

#### 2.1.2 Service Layer Implementation

**Authentication Service** (`frontend/src/services/AuthService.ts`):

```typescript
import { apiClient } from './ApiClient'
import type { LoginRequest, LoginResponse, RegisterRequest, User } from '@/types/auth'

export class AuthService {
  async login(credentials: LoginRequest): Promise<LoginResponse> {
    try {
      const response = await apiClient.post<LoginResponse>('/auth/login', {
        username: credentials.email,
        password: credentials.password
      })
      
      return response
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Login failed')
    }
  }

  async register(userData: RegisterRequest): Promise<{ message: string; user_id: number }> {
    try {
      return await apiClient.post('/auth/register', userData)
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Registration failed')
    }
  }

  async verifyToken(): Promise<{ valid: boolean; user: User }> {
    try {
      return await apiClient.get('/auth/verify')
    } catch (error: any) {
      throw new Error('Token verification failed')
    }
  }

  async logout(): Promise<void> {
    try {
      await apiClient.post('/auth/logout')
    } catch (error) {
      // Logout should succeed even if API call fails
      console.warn('Logout API call failed, but continuing with local logout')
    }
  }
}

export const authService = new AuthService()
```

### 2.2 State Management Integration

#### 2.2.1 Authentication Store

**Implementation** (`frontend/src/stores/authStore.ts`):

```typescript
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authService } from '@/services/AuthService'
import type { User, LoginRequest } from '@/types/auth'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('auth_token'))
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role || null)
  const hasRole = computed(() => (role: string) => userRole.value === role)
  const hasAnyRole = computed(() => (roles: string[]) => 
    userRole.value ? roles.includes(userRole.value) : false
  )

  // Actions
  async function login(credentials: LoginRequest): Promise<void> {
    isLoading.value = true
    error.value = null

    try {
      const response = await authService.login(credentials)
      
      // Store authentication data
      token.value = response.access_token
      user.value = response.user
      localStorage.setItem('auth_token', response.access_token)
      
      // Set token expiration
      const expirationTime = Date.now() + (response.expires_in * 1000)
      localStorage.setItem('token_expiration', expirationTime.toString())
      
    } catch (err: any) {
      error.value = err.message
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function logout(): Promise<void> {
    try {
      await authService.logout()
    } finally {
      // Clear local state regardless of API response
      user.value = null
      token.value = null
      localStorage.removeItem('auth_token')
      localStorage.removeItem('token_expiration')
    }
  }

  async function verifyToken(): Promise<boolean> {
    if (!token.value) return false

    try {
      const response = await authService.verifyToken()
      if (response.valid) {
        user.value = response.user
        return true
      } else {
        await logout()
        return false
      }
    } catch (error) {
      await logout()
      return false
    }
  }

  // Initialize store
  function initialize(): void {
    const storedToken = localStorage.getItem('auth_token')
    const expirationTime = localStorage.getItem('token_expiration')
    
    if (storedToken && expirationTime) {
      const now = Date.now()
      if (now < parseInt(expirationTime)) {
        token.value = storedToken
        verifyToken()
      } else {
        logout()
      }
    }
  }

  return {
    // State
    user,
    token,
    isLoading,
    error,
    
    // Getters
    isAuthenticated,
    userRole,
    hasRole,
    hasAnyRole,
    
    // Actions
    login,
    logout,
    verifyToken,
    initialize
  }
})
```

### 2.3 Error Handling Patterns

#### 2.3.1 Global Error Handler

```typescript
// Global error handling for API responses
export interface APIError {
  message: string
  status: number
  code?: string
  details?: any
}

export function handleAPIError(error: any): APIError {
  if (error.response) {
    // Server responded with error status
    return {
      message: error.response.data?.detail || 'Server error occurred',
      status: error.response.status,
      code: error.response.data?.code,
      details: error.response.data
    }
  } else if (error.request) {
    // Request made but no response received
    return {
      message: 'Network error - please check your connection',
      status: 0
    }
  } else {
    // Something else happened
    return {
      message: error.message || 'An unexpected error occurred',
      status: -1
    }
  }
}
```

#### 2.3.2 Component Error Handling

```vue
<template>
  <div class="email-analysis">
    <form @submit.prevent="analyzeEmail">
      <textarea v-model="emailContent" placeholder="Paste email content here..."></textarea>
      <button type="submit" :disabled="isAnalyzing">
        {{ isAnalyzing ? 'Analyzing...' : 'Analyze Email' }}
      </button>
    </form>

    <!-- Error Display -->
    <div v-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Results Display -->
    <div v-if="analysisResult" class="analysis-result">
      <!-- Result content -->
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { analysisService } from '@/services/AnalysisService'
import { handleAPIError } from '@/utils/errorHandling'

const emailContent = ref('')
const isAnalyzing = ref(false)
const error = ref<string | null>(null)
const analysisResult = ref(null)

async function analyzeEmail(): Promise<void> {
  if (!emailContent.value.trim()) {
    error.value = 'Please enter email content to analyze'
    return
  }

  isAnalyzing.value = true
  error.value = null

  try {
    analysisResult.value = await analysisService.analyzeEmail({
      email_content: emailContent.value,
      include_explanation: true,
      store_result: true
    })
  } catch (err: any) {
    const apiError = handleAPIError(err)
    error.value = apiError.message
  } finally {
    isAnalyzing.value = false
  }
}
</script>
```

---

## Database Schema and Technical Specifications

### 3.1 Complete Database Schema

#### 3.1.1 Core Tables Overview

**Database Type**: SQLite (Development) / PostgreSQL (Production)  
**ORM**: SQLAlchemy with Alembic migrations  
**Connection**: Async SQLAlchemy with connection pooling  

#### 3.1.2 User Management Schema

**Users Table** (`backend/models/user.py`):

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    
    -- Personal Information
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    phone VARCHAR(20),
    
    -- Role and Status
    role ENUM('user', 'security_analyst', 'admin', 'super_admin') DEFAULT 'user',
    status ENUM('active', 'inactive', 'suspended', 'pending_verification') DEFAULT 'pending_verification',
    
    -- Security Settings
    two_factor_enabled BOOLEAN DEFAULT FALSE,
    two_factor_secret VARCHAR(32),
    session_timeout_minutes INTEGER DEFAULT 30,
    
    -- Timestamps and Audit
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE,
    last_activity TIMESTAMP WITH TIME ZONE,
    login_count INTEGER DEFAULT 0,
    
    -- Profile Settings
    timezone VARCHAR(50) DEFAULT 'UTC',
    language VARCHAR(10) DEFAULT 'en',
    
    -- Audit Fields
    created_by INTEGER,
    last_modified_by INTEGER
);

-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role_status ON users(role, status);
CREATE INDEX idx_users_last_login ON users(last_login);
```

#### 3.1.3 Security Management Schema

**Threat Entries Table** (`backend/models/security.py`):

```sql
CREATE TABLE threat_entries (
    id INTEGER PRIMARY KEY,
    domain VARCHAR(255),
    ip_address VARCHAR(45), -- Support IPv6
    
    -- Threat Classification
    threat_level ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') DEFAULT 'MEDIUM',
    threat_category VARCHAR(100), -- phishing, malware, spam, etc.
    
    -- Statistics
    attack_count INTEGER DEFAULT 1,
    confirmed_attacks INTEGER DEFAULT 0,
    false_positive_reports INTEGER DEFAULT 0,
    
    -- AI Analysis
    ai_analysis_summary TEXT,
    ai_confidence FLOAT,
    ai_model_version VARCHAR(50),
    
    -- Timestamps
    first_detected TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_detected TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Source Tracking
    added_by_user_id INTEGER REFERENCES users(id),
    added_by_source VARCHAR(50) DEFAULT 'AI_DETECTION',
    added_reason TEXT,
    
    -- Validation
    is_validated BOOLEAN DEFAULT FALSE,
    validated_by_user_id INTEGER REFERENCES users(id),
    validated_at TIMESTAMP WITH TIME ZONE,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    expiry_date TIMESTAMP WITH TIME ZONE,
    
    -- Cross-validation data (JSON)
    external_validation JSON,
    cross_validation JSON
);

-- Performance indexes
CREATE INDEX idx_threat_domain_active ON threat_entries(domain, is_active);
CREATE INDEX idx_threat_ip_active ON threat_entries(ip_address, is_active);
CREATE INDEX idx_threat_level_detected ON threat_entries(threat_level, last_detected);
```

**Whitelist Entries Table**:

```sql
CREATE TABLE whitelist_entries (
    id INTEGER PRIMARY KEY,
    domain VARCHAR(255),
    ip_address VARCHAR(45),
    
    -- Entry Information
    added_by_user_id INTEGER REFERENCES users(id) NOT NULL,
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    reason TEXT NOT NULL,
    
    -- Approval Workflow
    approved_by_user_id INTEGER REFERENCES users(id),
    approved_at TIMESTAMP WITH TIME ZONE,
    approval_reason TEXT,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    expiry_date TIMESTAMP WITH TIME ZONE,
    
    -- Usage Statistics
    usage_count INTEGER DEFAULT 0,
    last_used TIMESTAMP WITH TIME ZONE
);
```

#### 3.1.4 Email Analysis Schema

**Email Analysis Table**:

```sql
CREATE TABLE email_analyses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    
    -- Email Content
    email_content TEXT NOT NULL,
    email_subject VARCHAR(500),
    sender_email VARCHAR(255),
    
    -- Analysis Results
    is_phishing BOOLEAN NOT NULL,
    confidence FLOAT NOT NULL,
    threat_level ENUM('LOW', 'MEDIUM', 'HIGH') NOT NULL,
    risk_score FLOAT,
    
    -- AI Analysis
    ai_explanation TEXT,
    ai_keywords JSON, -- Array of detected keywords
    ai_recommendations JSON, -- Array of recommendations
    
    -- Model Information
    detection_model_version VARCHAR(50),
    explanation_model_version VARCHAR(50),
    processing_strategy VARCHAR(20), -- LOCAL_ONLY, API_ONLY, HYBRID, FALLBACK
    
    -- Performance Metrics
    processing_time FLOAT, -- Seconds
    tokens_used INTEGER,
    cost_estimate FLOAT,
    
    -- Timestamps
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- User Feedback
    user_feedback ENUM('CORRECT', 'INCORRECT', 'PARTIALLY_CORRECT'),
    user_feedback_comment TEXT,
    feedback_submitted_at TIMESTAMP WITH TIME ZONE
);

-- Performance indexes
CREATE INDEX idx_email_analyses_user_date ON email_analyses(user_id, analyzed_at);
CREATE INDEX idx_email_analyses_phishing ON email_analyses(is_phishing, threat_level);
```

#### 3.1.5 Audit and Compliance Schema

**Audit Logs Table** (`backend/models/audit.py`):

```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY,
    
    -- Action Details
    action ENUM('USER_LOGIN', 'USER_LOGOUT', 'EMAIL_ANALYSIS', 'THREAT_ADDED', 'WHITELIST_UPDATED', ...) NOT NULL,
    resource_type VARCHAR(50) NOT NULL, -- user, threat_entry, whitelist_entry, etc.
    resource_id VARCHAR(100),
    
    -- User Information
    user_id INTEGER REFERENCES users(id),
    user_email VARCHAR(255),
    user_role VARCHAR(50),
    
    -- Session and Request Details
    session_id VARCHAR(255),
    ip_address VARCHAR(45),
    user_agent TEXT,
    
    -- Action Context
    description TEXT NOT NULL,
    result VARCHAR(20) NOT NULL, -- SUCCESS, FAILURE, PARTIAL
    error_message TEXT,
    
    -- Additional Data (JSON)
    old_values JSON, -- Previous state (for updates)
    new_values JSON, -- New state (for updates)
    context_data JSON, -- Additional context data
    
    -- Timing Information
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    duration_ms INTEGER, -- Action duration in milliseconds
    
    -- Security Classification
    severity VARCHAR(20) DEFAULT 'INFO', -- DEBUG, INFO, WARNING, ERROR, CRITICAL
    is_security_relevant BOOLEAN DEFAULT FALSE,
    requires_investigation BOOLEAN DEFAULT FALSE,
    
    -- Data Retention
    retention_category VARCHAR(50) DEFAULT 'STANDARD' -- STANDARD, EXTENDED, PERMANENT
);

-- Critical indexes for audit queries
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_user_action ON audit_logs(user_id, action);
CREATE INDEX idx_audit_logs_security ON audit_logs(is_security_relevant, severity);
CREATE INDEX idx_audit_logs_action_result ON audit_logs(action, result);
```

### 3.2 Database Relationships

#### 3.2.1 Entity Relationship Diagram

```
Users (1) ←→ (N) EmailAnalyses
Users (1) ←→ (N) ThreatEntries (added_by)
Users (1) ←→ (N) WhitelistEntries (added_by)
Users (1) ←→ (N) UserAppeals
Users (1) ←→ (N) AuditLogs
Users (1) ←→ (N) ThreatEntries (validated_by)
Users (1) ←→ (N) WhitelistEntries (approved_by)
```

#### 3.2.2 Foreign Key Constraints

**Implementation in SQLAlchemy**:

```python
# User relationships
class User(Base):
    # ... other fields ...
    
    # Relationships
    email_analyses = relationship("EmailAnalysis", back_populates="user")
    threat_entries_added = relationship("ThreatEntry", foreign_keys="ThreatEntry.added_by_user_id")
    threat_entries_validated = relationship("ThreatEntry", foreign_keys="ThreatEntry.validated_by_user_id")
    whitelist_entries_added = relationship("WhitelistEntry", foreign_keys="WhitelistEntry.added_by_user_id")
    whitelist_entries_approved = relationship("WhitelistEntry", foreign_keys="WhitelistEntry.approved_by_user_id")
    appeals = relationship("UserAppeal", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")

# Threat entry relationships
class ThreatEntry(Base):
    # ... other fields ...
    
    added_by = relationship("User", foreign_keys=[added_by_user_id], backref="threats_added")
    validated_by = relationship("User", foreign_keys=[validated_by_user_id], backref="threats_validated")
```

### 3.3 Configuration Management

#### 3.3.1 Database Configuration

**Environment-Based Configuration** (`backend/core/config.py`):

```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database Configuration
    DATABASE_URL: str = "sqlite+aiosqlite:///./backend/security_center.db"
    DATABASE_ECHO: bool = False  # Set to True for SQL query logging
    
    # Connection Pool Settings (for PostgreSQL)
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600
    
    # Migration Settings
    ALEMBIC_CONFIG: str = "alembic.ini"
    
    # Security Settings
    SECRET_KEY: str = "intelligent-security-center-dev-key-32chars-minimum-length"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    
    # CORS Settings
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

#### 3.3.2 Database Connection Management

**Async Database Setup** (`backend/core/database.py`):

```python
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from backend.core.config import get_settings

settings = get_settings()

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
)

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

async def get_db() -> AsyncSession:
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def close_db():
    """Close database connections"""
    await engine.dispose()
```

---

## Security and Deployment Considerations

### 4.1 Security Implementation

#### 4.1.1 JWT Token Security

**Token Configuration**:
```python
# JWT Settings
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
SECRET_KEY = "your-secret-key-here"  # Use strong, random key in production

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

#### 4.1.2 Password Security

**bcrypt Implementation**:
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
```

#### 4.1.3 Input Validation

**Pydantic Models for Validation**:
```python
from pydantic import BaseModel, EmailStr, Field, validator

class EmailAnalysisRequest(BaseModel):
    email_content: str = Field(..., min_length=10, max_length=50000)
    include_explanation: bool = True
    explanation_type: str = Field(default="detailed", regex="^(detailed|concise|structured)$")
    store_result: bool = True
    
    @validator('email_content')
    def validate_email_content(cls, v):
        if not v.strip():
            raise ValueError('Email content cannot be empty')
        return v.strip()
```

### 4.2 CORS Configuration

**CORS Setup** (`backend/main.py`):

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

### 4.3 Rate Limiting

**Rate Limiting Implementation**:
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@router.post("/analyze")
@limiter.limit("10/minute")  # Limit AI analysis requests
async def analyze_email(request: Request, ...):
    # Analysis logic
    pass
```

### 4.4 Deployment Configuration

#### 4.4.1 Production Environment Variables

```env
# Production Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost/security_center
DATABASE_ECHO=false

# Security
SECRET_KEY=your-production-secret-key-minimum-32-characters
DEBUG=false

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
ALLOWED_ORIGINS=["https://yourdomain.com"]

# AI Models
DETECTION_MODEL_PATH=/opt/models/Llama-Phishsense-1B
EXPLANATION_MODEL_PATH=/opt/models/Llama-3.2-1B-Pure
AI_DEVICE=cuda

# Monitoring
LOG_LEVEL=INFO
SENTRY_DSN=your-sentry-dsn
```

#### 4.4.2 Docker Configuration

**Dockerfile**:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:password@db/security_center
    depends_on:
      - db
    volumes:
      - ./models:/opt/models

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: security_center
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_BASE_URL=http://localhost:8000/api/v1

volumes:
  postgres_data:
```

---

## Conclusion

The REST API specification for the Intelligent Security Policy Center provides a comprehensive, production-ready interface for all system functionality. The API design follows RESTful principles with robust security, comprehensive error handling, and efficient integration patterns.

**Key Technical Achievements**:
- ✅ **Complete API Coverage** with 25+ endpoints across 6 modules
- ✅ **Robust Authentication** with JWT tokens and role-based access control
- ✅ **Comprehensive Database Schema** with proper relationships and indexing
- ✅ **Production-Ready Security** with input validation, rate limiting, and CORS
- ✅ **Efficient Frontend Integration** with TypeScript services and state management
- ✅ **Scalable Architecture** ready for enterprise deployment

The API successfully balances functionality, security, and performance while providing clear integration patterns for frontend development and third-party integrations.
