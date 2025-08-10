/**
 * Audit Trail Store
 * Manages system audit logs and compliance tracking
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { 
  AuditLog, 
  AuditAction,
  AuditStats,
  AuditLogResponse 
} from '@/types/audit'
import { AdminService } from '@/services/AdminService'
import { useAuthStore } from './authStore'

export const useAuditStore = defineStore('audit', () => {
  // State
  const auditLogs = ref<AuditLog[]>([])
  const auditStats = ref<AuditStats | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  // Pagination and filtering state
  const pagination = ref({
    page: 1,
    page_size: 50,
    total_count: 0,
    search: '',
    action: null as AuditAction | null,
    entity_type: null as string | null,
    user_id: null as number | null,
    start_date: null as string | null,
    end_date: null as string | null
  })

  // Services
  const adminService = new AdminService()
  const authStore = useAuthStore()

  // Getters
  const totalLogs = computed(() => auditLogs.value.length)
  const canViewAuditLogs = computed(() => authStore.isAdmin)
  
  const recentActivity = computed(() => 
    auditLogs.value.slice(0, 10).sort((a, b) => 
      new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
    )
  )

  const actionCounts = computed(() => {
    const counts: Record<string, number> = {}
    auditLogs.value.forEach(log => {
      counts[log.action] = (counts[log.action] || 0) + 1
    })
    return counts
  })

  const userActivityCounts = computed(() => {
    const counts: Record<number, number> = {}
    auditLogs.value.forEach(log => {
      counts[log.user_id] = (counts[log.user_id] || 0) + 1
    })
    return counts
  })

  // Actions
  const fetchAuditLogs = async (): Promise<void> => {
    if (!canViewAuditLogs.value) return

    isLoading.value = true
    error.value = null

    try {
      const response = await adminService.getAuditLogs({
        page: pagination.value.page,
        page_size: pagination.value.page_size,
        search: pagination.value.search,
        action: pagination.value.action,
        entity_type: pagination.value.entity_type,
        user_id: pagination.value.user_id,
        start_date: pagination.value.start_date,
        end_date: pagination.value.end_date
      })

      auditLogs.value = response.logs
      pagination.value.total_count = response.total_count
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch audit logs'
    } finally {
      isLoading.value = false
    }
  }

  const fetchAuditStats = async (): Promise<void> => {
    if (!canViewAuditLogs.value) return

    try {
      const stats = await adminService.getAuditStats()
      auditStats.value = stats
    } catch (err: any) {
      console.error('Failed to fetch audit stats:', err)
    }
  }

  const searchAuditLogs = async (searchQuery: string): Promise<void> => {
    pagination.value.search = searchQuery
    pagination.value.page = 1 // Reset to first page
    await fetchAuditLogs()
  }

  const filterByAction = async (action: AuditAction | null): Promise<void> => {
    pagination.value.action = action
    pagination.value.page = 1
    await fetchAuditLogs()
  }

  const filterByEntityType = async (entityType: string | null): Promise<void> => {
    pagination.value.entity_type = entityType
    pagination.value.page = 1
    await fetchAuditLogs()
  }

  const filterByUser = async (userId: number | null): Promise<void> => {
    pagination.value.user_id = userId
    pagination.value.page = 1
    await fetchAuditLogs()
  }

  const filterByDateRange = async (startDate: string | null, endDate: string | null): Promise<void> => {
    pagination.value.start_date = startDate
    pagination.value.end_date = endDate
    pagination.value.page = 1
    await fetchAuditLogs()
  }

  const exportAuditLogs = async (format: 'csv' | 'json' = 'csv'): Promise<void> => {
    if (!canViewAuditLogs.value) return

    try {
      const response = await adminService.exportAuditLogs({
        format,
        filters: {
          search: pagination.value.search,
          action: pagination.value.action,
          entity_type: pagination.value.entity_type,
          user_id: pagination.value.user_id,
          start_date: pagination.value.start_date,
          end_date: pagination.value.end_date
        }
      })

      // Create download link
      const blob = new Blob([response.data], { 
        type: format === 'csv' ? 'text/csv' : 'application/json' 
      })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `audit-logs-${new Date().toISOString().split('T')[0]}.${format}`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to export audit logs'
    }
  }

  const getAuditLogById = async (logId: number): Promise<AuditLog | null> => {
    try {
      const log = await adminService.getAuditLogById(logId)
      return log
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch audit log details'
      return null
    }
  }

  const updatePagination = (updates: Partial<typeof pagination.value>): void => {
    pagination.value = { ...pagination.value, ...updates }
  }

  const clearFilters = (): void => {
    pagination.value = {
      page: 1,
      page_size: 50,
      total_count: pagination.value.total_count,
      search: '',
      action: null,
      entity_type: null,
      user_id: null,
      start_date: null,
      end_date: null
    }
  }

  const clearError = (): void => {
    error.value = null
  }

  const resetStore = (): void => {
    auditLogs.value = []
    auditStats.value = null
    error.value = null
    pagination.value = {
      page: 1,
      page_size: 50,
      total_count: 0,
      search: '',
      action: null,
      entity_type: null,
      user_id: null,
      start_date: null,
      end_date: null
    }
  }

  // Real-time audit logging (for current user actions)
  const logUserAction = async (
    action: AuditAction,
    entityType: string,
    entityId: string,
    details?: Record<string, any>
  ): Promise<void> => {
    try {
      await adminService.createAuditLog({
        action,
        entity_type: entityType,
        entity_id: entityId,
        details: details || {},
        user_id: authStore.user?.id || 0,
        ip_address: '', // Will be filled by backend
        user_agent: navigator.userAgent
      })
    } catch (err: any) {
      console.error('Failed to log user action:', err)
    }
  }

  return {
    // State
    auditLogs,
    auditStats,
    isLoading,
    error,
    pagination,

    // Getters
    totalLogs,
    canViewAuditLogs,
    recentActivity,
    actionCounts,
    userActivityCounts,

    // Actions
    fetchAuditLogs,
    fetchAuditStats,
    searchAuditLogs,
    filterByAction,
    filterByEntityType,
    filterByUser,
    filterByDateRange,
    exportAuditLogs,
    getAuditLogById,
    updatePagination,
    clearFilters,
    clearError,
    resetStore,
    logUserAction
  }
})
