/**
 * Appeal Management Store
 * Handles user appeals and admin processing workflows
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { 
  Appeal, 
  AppealSubmissionRequest, 
  AppealDecisionRequest,
  AppealStats,
  AppealListResponse 
} from '@/types/appeal'
import { AdminService } from '@/services/AdminService'
import { useAuthStore } from './authStore'

export const useAppealStore = defineStore('appeal', () => {
  // State
  const appeals = ref<Appeal[]>([])
  const userAppeals = ref<Appeal[]>([])
  const pendingAppeals = ref<Appeal[]>([])
  const appealStats = ref<AppealStats | null>(null)
  const currentAppeal = ref<Appeal | null>(null)
  const isLoading = ref(false)
  const isSubmitting = ref(false)
  const error = ref<string | null>(null)

  // Pagination state
  const pagination = ref({
    page: 1,
    page_size: 20,
    total_count: 0,
    search: '',
    status: null as string | null,
    appeal_type: null as string | null
  })

  // Services
  const adminService = new AdminService()
  const authStore = useAuthStore()

  // Getters
  const totalAppeals = computed(() => appeals.value.length)
  const pendingCount = computed(() => pendingAppeals.value.length)
  const approvedCount = computed(() => 
    appeals.value.filter(appeal => appeal.status === 'approved').length
  )
  const rejectedCount = computed(() => 
    appeals.value.filter(appeal => appeal.status === 'rejected').length
  )

  const canManageAppeals = computed(() => authStore.isAdmin)

  // Actions
  const submitAppeal = async (appealData: AppealSubmissionRequest): Promise<boolean> => {
    isSubmitting.value = true
    error.value = null

    try {
      const response = await adminService.submitAppeal(appealData)
      
      // Add to user appeals if successful
      if (response.id) {
        const newAppeal: Appeal = {
          id: response.id,
          user_id: authStore.user?.id || 0,
          domain: appealData.domain,
          appeal_type: appealData.appeal_type,
          reason: appealData.reason,
          status: 'pending',
          submitted_at: new Date().toISOString(),
          email_content: appealData.email_content,
          priority: appealData.priority || 'medium'
        }
        
        userAppeals.value.unshift(newAppeal)
        return true
      }
      return false
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to submit appeal'
      return false
    } finally {
      isSubmitting.value = false
    }
  }

  const fetchUserAppeals = async (): Promise<void> => {
    isLoading.value = true
    error.value = null

    try {
      const response = await adminService.getUserAppeals({
        page: pagination.value.page,
        page_size: pagination.value.page_size
      })

      userAppeals.value = response.appeals
      pagination.value.total_count = response.total_count
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch user appeals'
    } finally {
      isLoading.value = false
    }
  }

  const fetchPendingAppeals = async (): Promise<void> => {
    if (!canManageAppeals.value) return

    isLoading.value = true
    error.value = null

    try {
      const response = await adminService.getPendingAppeals({
        page: pagination.value.page,
        page_size: pagination.value.page_size
      })

      pendingAppeals.value = response.appeals
      pagination.value.total_count = response.total_count
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch pending appeals'
    } finally {
      isLoading.value = false
    }
  }

  const fetchAllAppeals = async (): Promise<void> => {
    if (!canManageAppeals.value) return

    isLoading.value = true
    error.value = null

    try {
      const response = await adminService.getAllAppeals({
        page: pagination.value.page,
        page_size: pagination.value.page_size,
        search: pagination.value.search,
        status: pagination.value.status,
        appeal_type: pagination.value.appeal_type
      })

      appeals.value = response.appeals
      pagination.value.total_count = response.total_count
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch appeals'
    } finally {
      isLoading.value = false
    }
  }

  const processAppeal = async (
    appealId: number, 
    decision: AppealDecisionRequest
  ): Promise<boolean> => {
    if (!canManageAppeals.value) return false

    isSubmitting.value = true
    error.value = null

    try {
      const response = await adminService.processAppeal(appealId, decision)
      
      if (response.success) {
        // Update local state
        const updateAppealInArray = (appealArray: Appeal[]) => {
          const index = appealArray.findIndex(appeal => appeal.id === appealId)
          if (index !== -1) {
            appealArray[index] = {
              ...appealArray[index],
              status: decision.decision,
              processed_at: new Date().toISOString(),
              processed_by: authStore.user?.id || 0,
              admin_decision: decision.admin_response,
              admin_reason: decision.resolution_notes
            }
          }
        }

        updateAppealInArray(appeals.value)
        updateAppealInArray(pendingAppeals.value)
        
        // Remove from pending if processed
        if (decision.decision !== 'pending') {
          pendingAppeals.value = pendingAppeals.value.filter(
            appeal => appeal.id !== appealId
          )
        }

        return true
      }
      return false
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to process appeal'
      return false
    } finally {
      isSubmitting.value = false
    }
  }

  const fetchAppealStats = async (): Promise<void> => {
    if (!canManageAppeals.value) return

    try {
      const stats = await adminService.getAppealStats()
      appealStats.value = stats
    } catch (err: any) {
      console.error('Failed to fetch appeal stats:', err)
    }
  }

  const getAppealById = async (appealId: number): Promise<Appeal | null> => {
    try {
      const appeal = await adminService.getAppealById(appealId)
      currentAppeal.value = appeal
      return appeal
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch appeal details'
      return null
    }
  }

  const updatePagination = (updates: Partial<typeof pagination.value>): void => {
    pagination.value = { ...pagination.value, ...updates }
  }

  const clearError = (): void => {
    error.value = null
  }

  const resetStore = (): void => {
    appeals.value = []
    userAppeals.value = []
    pendingAppeals.value = []
    appealStats.value = null
    currentAppeal.value = null
    error.value = null
    pagination.value = {
      page: 1,
      page_size: 20,
      total_count: 0,
      search: '',
      status: null,
      appeal_type: null
    }
  }

  return {
    // State
    appeals,
    userAppeals,
    pendingAppeals,
    appealStats,
    currentAppeal,
    isLoading,
    isSubmitting,
    error,
    pagination,

    // Getters
    totalAppeals,
    pendingCount,
    approvedCount,
    rejectedCount,
    canManageAppeals,

    // Actions
    submitAppeal,
    fetchUserAppeals,
    fetchPendingAppeals,
    fetchAllAppeals,
    processAppeal,
    fetchAppealStats,
    getAppealById,
    updatePagination,
    clearError,
    resetStore
  }
})
