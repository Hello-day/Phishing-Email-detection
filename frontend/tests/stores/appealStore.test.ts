/**
 * Appeal Store Tests
 * Tests for appeal management state and actions
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAppealStore } from '@/stores/appealStore'
import { useAuthStore } from '@/stores/authStore'
import { AdminService } from '@/services/AdminService'

// Mock AdminService
vi.mock('@/services/AdminService')

describe('Appeal Store', () => {
  let appealStore: any
  let authStore: any
  let mockAdminService: any

  beforeEach(() => {
    setActivePinia(createPinia())
    appealStore = useAppealStore()
    authStore = useAuthStore()
    
    // Mock authenticated admin user
    authStore.user = global.createMockUser({ role: 'admin' })
    authStore.token = 'mock-token'
    
    // Mock AdminService methods
    mockAdminService = {
      submitAppeal: vi.fn(),
      getUserAppeals: vi.fn(),
      getPendingAppeals: vi.fn(),
      getAllAppeals: vi.fn(),
      processAppeal: vi.fn(),
      getAppealStats: vi.fn(),
      getAppealById: vi.fn(),
    }
    
    AdminService.prototype.submitAppeal = mockAdminService.submitAppeal
    AdminService.prototype.getUserAppeals = mockAdminService.getUserAppeals
    AdminService.prototype.getPendingAppeals = mockAdminService.getPendingAppeals
    AdminService.prototype.getAllAppeals = mockAdminService.getAllAppeals
    AdminService.prototype.processAppeal = mockAdminService.processAppeal
    AdminService.prototype.getAppealStats = mockAdminService.getAppealStats
    AdminService.prototype.getAppealById = mockAdminService.getAppealById
  })

  describe('Initial State', () => {
    it('has correct initial state', () => {
      expect(appealStore.appeals).toEqual([])
      expect(appealStore.userAppeals).toEqual([])
      expect(appealStore.pendingAppeals).toEqual([])
      expect(appealStore.appealStats).toBeNull()
      expect(appealStore.currentAppeal).toBeNull()
      expect(appealStore.isLoading).toBe(false)
      expect(appealStore.isSubmitting).toBe(false)
      expect(appealStore.error).toBeNull()
    })

    it('has correct pagination defaults', () => {
      expect(appealStore.pagination).toEqual({
        page: 1,
        page_size: 20,
        total_count: 0,
        search: '',
        status: null,
        appeal_type: null
      })
    })
  })

  describe('Getters', () => {
    beforeEach(() => {
      appealStore.appeals = [
        global.createMockAppeal({ id: 1, status: 'pending' }),
        global.createMockAppeal({ id: 2, status: 'approved' }),
        global.createMockAppeal({ id: 3, status: 'rejected' }),
        global.createMockAppeal({ id: 4, status: 'pending' })
      ]
    })

    it('calculates total appeals correctly', () => {
      expect(appealStore.totalAppeals).toBe(4)
    })

    it('calculates pending count correctly', () => {
      appealStore.pendingAppeals = [
        global.createMockAppeal({ id: 1, status: 'pending' }),
        global.createMockAppeal({ id: 4, status: 'pending' })
      ]
      expect(appealStore.pendingCount).toBe(2)
    })

    it('calculates approved count correctly', () => {
      expect(appealStore.approvedCount).toBe(1)
    })

    it('calculates rejected count correctly', () => {
      expect(appealStore.rejectedCount).toBe(1)
    })

    it('determines admin permissions correctly', () => {
      expect(appealStore.canManageAppeals).toBe(true)
      
      authStore.user = global.createMockUser({ role: 'user' })
      expect(appealStore.canManageAppeals).toBe(false)
    })
  })

  describe('Appeal Submission', () => {
    it('submits appeal successfully', async () => {
      const appealData = {
        domain: 'example.com',
        appeal_type: 'review_request',
        reason: 'False positive detection',
        email_content: 'Original email content',
        priority: 'medium'
      }

      mockAdminService.submitAppeal.mockResolvedValue({ id: 123 })

      const result = await appealStore.submitAppeal(appealData)

      expect(result).toBe(true)
      expect(mockAdminService.submitAppeal).toHaveBeenCalledWith(appealData)
      expect(appealStore.userAppeals).toHaveLength(1)
      expect(appealStore.userAppeals[0]).toMatchObject({
        id: 123,
        domain: 'example.com',
        status: 'pending'
      })
    })

    it('handles appeal submission failure', async () => {
      const appealData = {
        domain: 'example.com',
        appeal_type: 'review_request',
        reason: 'Test reason'
      }

      mockAdminService.submitAppeal.mockRejectedValue(
        new Error('Submission failed')
      )

      const result = await appealStore.submitAppeal(appealData)

      expect(result).toBe(false)
      expect(appealStore.error).toContain('Submission failed')
      expect(appealStore.userAppeals).toHaveLength(0)
    })

    it('sets loading state during submission', async () => {
      const appealData = {
        domain: 'example.com',
        appeal_type: 'review_request',
        reason: 'Test reason'
      }

      let resolvePromise: any
      mockAdminService.submitAppeal.mockReturnValue(
        new Promise(resolve => { resolvePromise = resolve })
      )

      const submissionPromise = appealStore.submitAppeal(appealData)
      
      expect(appealStore.isSubmitting).toBe(true)
      
      resolvePromise({ id: 123 })
      await submissionPromise
      
      expect(appealStore.isSubmitting).toBe(false)
    })
  })

  describe('Fetching Appeals', () => {
    it('fetches user appeals successfully', async () => {
      const mockResponse = {
        appeals: [
          global.createMockAppeal({ id: 1 }),
          global.createMockAppeal({ id: 2 })
        ],
        total_count: 2
      }

      mockAdminService.getUserAppeals.mockResolvedValue(mockResponse)

      await appealStore.fetchUserAppeals()

      expect(mockAdminService.getUserAppeals).toHaveBeenCalledWith({
        page: 1,
        page_size: 20
      })
      expect(appealStore.userAppeals).toEqual(mockResponse.appeals)
      expect(appealStore.pagination.total_count).toBe(2)
    })

    it('fetches pending appeals for admins', async () => {
      const mockResponse = {
        appeals: [global.createMockAppeal({ status: 'pending' })],
        total_count: 1
      }

      mockAdminService.getPendingAppeals.mockResolvedValue(mockResponse)

      await appealStore.fetchPendingAppeals()

      expect(mockAdminService.getPendingAppeals).toHaveBeenCalled()
      expect(appealStore.pendingAppeals).toEqual(mockResponse.appeals)
    })

    it('does not fetch pending appeals for non-admins', async () => {
      authStore.user = global.createMockUser({ role: 'user' })

      await appealStore.fetchPendingAppeals()

      expect(mockAdminService.getPendingAppeals).not.toHaveBeenCalled()
    })

    it('handles fetch errors gracefully', async () => {
      mockAdminService.getUserAppeals.mockRejectedValue(
        new Error('Fetch failed')
      )

      await appealStore.fetchUserAppeals()

      expect(appealStore.error).toContain('Fetch failed')
      expect(appealStore.userAppeals).toEqual([])
    })
  })

  describe('Appeal Processing', () => {
    beforeEach(() => {
      appealStore.appeals = [global.createMockAppeal({ id: 1, status: 'pending' })]
      appealStore.pendingAppeals = [global.createMockAppeal({ id: 1, status: 'pending' })]
    })

    it('processes appeal approval successfully', async () => {
      const decision = {
        decision: 'approved',
        admin_response: 'Appeal approved after review',
        resolution_notes: 'False positive confirmed'
      }

      mockAdminService.processAppeal.mockResolvedValue({ success: true })

      const result = await appealStore.processAppeal(1, decision)

      expect(result).toBe(true)
      expect(mockAdminService.processAppeal).toHaveBeenCalledWith(1, decision)
      expect(appealStore.appeals[0].status).toBe('approved')
      expect(appealStore.pendingAppeals).toHaveLength(0)
    })

    it('processes appeal rejection successfully', async () => {
      const decision = {
        decision: 'rejected',
        admin_response: 'Appeal rejected',
        resolution_notes: 'Security threat confirmed'
      }

      mockAdminService.processAppeal.mockResolvedValue({ success: true })

      const result = await appealStore.processAppeal(1, decision)

      expect(result).toBe(true)
      expect(appealStore.appeals[0].status).toBe('rejected')
      expect(appealStore.pendingAppeals).toHaveLength(0)
    })

    it('handles processing errors', async () => {
      const decision = {
        decision: 'approved',
        admin_response: 'Test response'
      }

      mockAdminService.processAppeal.mockRejectedValue(
        new Error('Processing failed')
      )

      const result = await appealStore.processAppeal(1, decision)

      expect(result).toBe(false)
      expect(appealStore.error).toContain('Processing failed')
    })

    it('prevents non-admins from processing appeals', async () => {
      authStore.user = global.createMockUser({ role: 'user' })

      const decision = { decision: 'approved', admin_response: 'Test' }
      const result = await appealStore.processAppeal(1, decision)

      expect(result).toBe(false)
      expect(mockAdminService.processAppeal).not.toHaveBeenCalled()
    })
  })

  describe('Pagination and Filtering', () => {
    it('updates pagination correctly', () => {
      appealStore.updatePagination({ page: 2, search: 'test' })

      expect(appealStore.pagination.page).toBe(2)
      expect(appealStore.pagination.search).toBe('test')
    })

    it('fetches appeals with filters', async () => {
      appealStore.updatePagination({
        search: 'example.com',
        status: 'pending',
        appeal_type: 'review_request'
      })

      mockAdminService.getAllAppeals.mockResolvedValue({
        appeals: [],
        total_count: 0
      })

      await appealStore.fetchAllAppeals()

      expect(mockAdminService.getAllAppeals).toHaveBeenCalledWith({
        page: 1,
        page_size: 20,
        search: 'example.com',
        status: 'pending',
        appeal_type: 'review_request'
      })
    })
  })

  describe('Store Management', () => {
    it('clears errors', () => {
      appealStore.error = 'Test error'
      appealStore.clearError()
      expect(appealStore.error).toBeNull()
    })

    it('resets store to initial state', () => {
      appealStore.appeals = [global.createMockAppeal()]
      appealStore.error = 'Test error'
      appealStore.pagination.page = 5

      appealStore.resetStore()

      expect(appealStore.appeals).toEqual([])
      expect(appealStore.error).toBeNull()
      expect(appealStore.pagination.page).toBe(1)
    })
  })
})
