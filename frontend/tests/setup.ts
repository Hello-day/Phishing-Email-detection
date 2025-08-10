/**
 * Test Setup Configuration
 * Global test setup for Vue.js components and services
 */

import { config } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { vi } from 'vitest'

// Mock global objects
Object.defineProperty(window, 'localStorage', {
  value: {
    getItem: vi.fn(),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
  writable: true,
})

Object.defineProperty(window, 'sessionStorage', {
  value: {
    getItem: vi.fn(),
    setItem: vi.fn(),
    removeItem: vi.fn(),
    clear: vi.fn(),
  },
  writable: true,
})

// Mock navigator
Object.defineProperty(window, 'navigator', {
  value: {
    userAgent: 'test-agent',
  },
  writable: true,
})

// Global Vue Test Utils configuration
config.global.plugins = [createPinia()]

// Mock API client
vi.mock('@/services/ApiClient', () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))

// Mock router
vi.mock('vue-router', () => ({
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
    go: vi.fn(),
    back: vi.fn(),
    forward: vi.fn(),
  }),
  useRoute: () => ({
    path: '/',
    name: 'Home',
    params: {},
    query: {},
    meta: {},
  }),
}))

// Global test utilities
global.createMockUser = (overrides = {}) => ({
  id: 1,
  email: 'test@example.com',
  username: 'testuser',
  first_name: 'Test',
  last_name: 'User',
  role: 'user',
  status: 'active',
  is_active: true,
  is_verified: true,
  created_at: '2024-01-01T00:00:00Z',
  failed_login_attempts: 0,
  ...overrides,
})

global.createMockThreatEntry = (overrides = {}) => ({
  id: 1,
  domain: 'malicious-site.com',
  ip_address: '192.168.1.100',
  threat_level: 'high',
  attack_count: 5,
  first_detected: '2024-01-01T00:00:00Z',
  last_updated: '2024-01-01T12:00:00Z',
  ai_analysis_summary: 'Detected phishing patterns',
  cross_validation: {},
  added_by: 'AI_SYSTEM',
  ...overrides,
})

global.createMockAppeal = (overrides = {}) => ({
  id: 1,
  user_id: 1,
  domain: 'example.com',
  appeal_type: 'review_request',
  reason: 'False positive detection',
  status: 'pending',
  submitted_at: '2024-01-01T00:00:00Z',
  priority: 'medium',
  ...overrides,
})

global.createMockAnalysisResult = (overrides = {}) => ({
  id: 'analysis_123',
  content: 'Test email content',
  riskLevel: 'medium',
  riskScore: 0.6,
  analysis: {
    summary: 'Test analysis summary',
    reasoning: ['Test reasoning'],
    confidence: 0.8,
    keyIndicators: ['test'],
    riskFactors: [],
    generatedBy: 'HYBRID',
    modelVersion: 'test-v1',
    processingTime: 100,
  },
  keywords: ['test', 'email'],
  recommendations: ['Test recommendation'],
  analyzedAt: new Date(),
  userId: '1',
  modelMetadata: {
    processingStrategy: 'HYBRID',
    totalProcessingTime: 100,
    costEstimate: 0.01,
  },
  ...overrides,
})

// Console error suppression for tests
const originalError = console.error
beforeAll(() => {
  console.error = (...args: any[]) => {
    if (
      typeof args[0] === 'string' &&
      args[0].includes('Warning: ReactDOM.render is no longer supported')
    ) {
      return
    }
    originalError.call(console, ...args)
  }
})

afterAll(() => {
  console.error = originalError
})
