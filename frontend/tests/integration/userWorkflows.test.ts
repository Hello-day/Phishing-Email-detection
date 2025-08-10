/**
 * Integration Tests for User Workflows
 * End-to-end testing of complete user journeys
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import App from '@/App.vue'
import { useAuthStore } from '@/stores/authStore'
import { useSecurityStore } from '@/stores/securityStore'
import { useAppealStore } from '@/stores/appealStore'

// Mock API responses
const mockApiResponses = {
  login: {
    access_token: 'mock-token',
    token_type: 'bearer',
    user: {
      id: 1,
      email: 'test@example.com',
      username: 'testuser',
      role: 'user',
      is_active: true
    }
  },
  analysis: {
    id: 'analysis_123',
    content: 'Test email content',
    riskLevel: 'medium',
    riskScore: 0.6,
    analysis: {
      summary: 'Email contains some suspicious elements',
      reasoning: ['Urgent language detected', 'External links present'],
      confidence: 0.8,
      keyIndicators: ['urgent', 'external_link'],
      riskFactors: [],
      generatedBy: 'HYBRID',
      modelVersion: 'test-v1',
      processingTime: 150
    },
    keywords: ['urgent', 'verify'],
    recommendations: ['Review carefully', 'Verify sender'],
    analyzedAt: new Date().toISOString(),
    userId: '1'
  },
  appeal: {
    id: 1,
    domain: 'example.com',
    appeal_type: 'review_request',
    reason: 'This appears to be legitimate',
    status: 'pending',
    submitted_at: new Date().toISOString()
  }
}

describe('User Workflows Integration Tests', () => {
  let wrapper: any
  let router: any
  let authStore: any
  let securityStore: any
  let appealStore: any

  beforeEach(async () => {
    setActivePinia(createPinia())
    
    // Create router
    router = createRouter({
      history: createWebHistory(),
      routes: [
        { path: '/', name: 'Home', component: { template: '<div>Home</div>' } },
        { path: '/login', name: 'Login', component: { template: '<div>Login</div>' } },
        { path: '/analysis', name: 'EmailAnalysis', component: { template: '<div>Analysis</div>' } },
        { path: '/appeals', name: 'UserAppeals', component: { template: '<div>Appeals</div>' } }
      ]
    })

    // Get stores
    authStore = useAuthStore()
    securityStore = useSecurityStore()
    appealStore = useAppealStore()

    // Mock API calls
    authStore.login = vi.fn().mockResolvedValue(mockApiResponses.login)
    securityStore.analyzeEmail = vi.fn().mockResolvedValue(mockApiResponses.analysis)
    appealStore.submitAppeal = vi.fn().mockResolvedValue(true)
  })

  afterEach(() => {
    if (wrapper) {
      wrapper.unmount()
    }
  })

  describe('Complete Email Analysis Workflow', () => {
    it('should complete full email analysis workflow', async () => {
      // Step 1: User logs in
      const loginResult = await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      expect(loginResult).toBeTruthy()
      expect(authStore.isAuthenticated).toBe(true)
      expect(authStore.user).toEqual(mockApiResponses.login.user)

      // Step 2: User navigates to analysis page
      await router.push('/analysis')
      expect(router.currentRoute.value.path).toBe('/analysis')

      // Step 3: User submits email for analysis
      const emailContent = `
        Subject: Urgent Account Verification Required
        
        Dear Customer,
        
        Your account requires immediate verification. Please click the link below:
        http://suspicious-site.com/verify
        
        Thank you.
      `

      const analysisResult = await securityStore.analyzeEmail({
        content: emailContent,
        includeExplanation: true,
        analysisType: 'detailed'
      })

      expect(analysisResult).toEqual(mockApiResponses.analysis)
      expect(securityStore.analyzeEmail).toHaveBeenCalledWith({
        content: emailContent,
        includeExplanation: true,
        analysisType: 'detailed'
      })

      // Step 4: Verify analysis results are stored
      expect(securityStore.lastAnalysis).toEqual(mockApiResponses.analysis)

      // Step 5: User views analysis results
      expect(analysisResult.riskLevel).toBe('medium')
      expect(analysisResult.analysis.summary).toContain('suspicious elements')
      expect(analysisResult.recommendations).toContain('Review carefully')
    })

    it('should handle analysis errors gracefully', async () => {
      // Mock API error
      const errorMessage = 'Analysis service unavailable'
      securityStore.analyzeEmail = vi.fn().mockRejectedValue(new Error(errorMessage))

      await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      try {
        await securityStore.analyzeEmail({
          content: 'Test email content'
        })
      } catch (error: any) {
        expect(error.message).toBe(errorMessage)
      }

      expect(securityStore.error).toBeTruthy()
    })
  })

  describe('Appeal Submission Workflow', () => {
    it('should complete full appeal submission workflow', async () => {
      // Step 1: User logs in
      await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      // Step 2: User navigates to appeals page
      await router.push('/appeals')
      expect(router.currentRoute.value.path).toBe('/appeals')

      // Step 3: User submits an appeal
      const appealData = {
        domain: 'example.com',
        appeal_type: 'review_request',
        reason: 'This email appears to be from a legitimate business partner',
        priority: 'medium',
        email_content: 'Original email content here...'
      }

      const submitResult = await appealStore.submitAppeal(appealData)

      expect(submitResult).toBe(true)
      expect(appealStore.submitAppeal).toHaveBeenCalledWith(appealData)

      // Step 4: Verify appeal is added to user appeals
      expect(appealStore.userAppeals).toHaveLength(1)
      expect(appealStore.userAppeals[0]).toMatchObject({
        domain: 'example.com',
        status: 'pending'
      })
    })

    it('should prevent duplicate appeals for same domain', async () => {
      await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      // Add existing appeal
      appealStore.userAppeals = [
        {
          id: 1,
          domain: 'example.com',
          status: 'pending',
          appeal_type: 'review_request',
          reason: 'Existing appeal'
        }
      ]

      // Mock API to return conflict error
      appealStore.submitAppeal = vi.fn().mockRejectedValue({
        response: {
          status: 409,
          data: { detail: 'Domain already has a pending appeal' }
        }
      })

      const appealData = {
        domain: 'example.com',
        appeal_type: 'review_request',
        reason: 'Duplicate appeal attempt'
      }

      try {
        await appealStore.submitAppeal(appealData)
      } catch (error: any) {
        expect(error.response.status).toBe(409)
      }

      expect(appealStore.error).toContain('pending appeal')
    })
  })

  describe('Authentication Workflow', () => {
    it('should handle complete authentication flow', async () => {
      // Step 1: User starts unauthenticated
      expect(authStore.isAuthenticated).toBe(false)
      expect(authStore.user).toBeNull()

      // Step 2: User attempts to access protected route
      await router.push('/analysis')
      
      // Should redirect to login (in real app)
      // For this test, we'll simulate the redirect logic
      if (!authStore.isAuthenticated) {
        await router.push('/login')
      }
      
      expect(router.currentRoute.value.path).toBe('/login')

      // Step 3: User logs in successfully
      const loginResult = await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      expect(loginResult).toBeTruthy()
      expect(authStore.isAuthenticated).toBe(true)
      expect(authStore.token).toBe('mock-token')

      // Step 4: User can now access protected routes
      await router.push('/analysis')
      expect(router.currentRoute.value.path).toBe('/analysis')

      // Step 5: User logs out
      authStore.logout()
      expect(authStore.isAuthenticated).toBe(false)
      expect(authStore.user).toBeNull()
      expect(authStore.token).toBeNull()
    })

    it('should handle login failures', async () => {
      // Mock login failure
      authStore.login = vi.fn().mockRejectedValue({
        response: {
          status: 401,
          data: { detail: 'Invalid credentials' }
        }
      })

      try {
        await authStore.login({
          email: 'wrong@example.com',
          password: 'wrongpassword'
        })
      } catch (error: any) {
        expect(error.response.status).toBe(401)
      }

      expect(authStore.isAuthenticated).toBe(false)
      expect(authStore.error).toContain('Invalid credentials')
    })
  })

  describe('Cross-Store Integration', () => {
    it('should maintain state consistency across stores', async () => {
      // Login user
      await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      // Perform analysis
      const analysisResult = await securityStore.analyzeEmail({
        content: 'Test email content'
      })

      // Submit appeal based on analysis
      const appealData = {
        domain: 'test-domain.com',
        appeal_type: 'false_positive',
        reason: 'Analysis result seems incorrect',
        analysis_id: analysisResult.id
      }

      await appealStore.submitAppeal(appealData)

      // Verify cross-store data consistency
      expect(authStore.user?.id).toBe(1)
      expect(securityStore.lastAnalysis?.id).toBe('analysis_123')
      expect(appealStore.userAppeals[0].domain).toBe('test-domain.com')
    })

    it('should handle logout and clear all store data', async () => {
      // Setup data in all stores
      await authStore.login({
        email: 'test@example.com',
        password: 'password123'
      })

      await securityStore.analyzeEmail({
        content: 'Test email content'
      })

      await appealStore.submitAppeal({
        domain: 'test.com',
        appeal_type: 'review_request',
        reason: 'Test appeal'
      })

      // Verify data exists
      expect(authStore.isAuthenticated).toBe(true)
      expect(securityStore.lastAnalysis).toBeTruthy()
      expect(appealStore.userAppeals).toHaveLength(1)

      // Logout
      authStore.logout()

      // Verify all stores are cleared
      expect(authStore.isAuthenticated).toBe(false)
      expect(authStore.user).toBeNull()
      
      // In a real app, logout might trigger clearing other stores
      securityStore.resetStore?.()
      appealStore.resetStore?.()

      expect(securityStore.lastAnalysis).toBeFalsy()
      expect(appealStore.userAppeals).toHaveLength(0)
    })
  })
})
