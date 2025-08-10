/**
 * Administration API Service
 */

import { apiClient } from './ApiClient'
import type { 
  AuditLog,
  AuditLogsResponse,
  AuditLogFilters,
  SystemHealth,
  SystemStats,
  MaintenanceTask,
  AuditAction
} from '@/types/audit'
import type { 
  AppealProcessRequest,
  AppealDecision
} from '@/types/appeal'

export class AdminService {
  private readonly baseUrl = '/admin'

  // Appeal Processing
  async getPendingAppeals(params?: {
    page?: number
    page_size?: number
  }): Promise<{
    appeals: any[]
    total_count: number
    page: number
    page_size: number
  }> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())

    const url = `${this.baseUrl}/appeals/pending${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get(url)
  }

  async processAppeal(appealId: number, decision: AppealProcessRequest): Promise<{
    message: string
    appeal_id: number
    decision: string
    processed_by: string
    processed_at: string
  }> {
    return await apiClient.post(`${this.baseUrl}/appeals/${appealId}/process`, decision)
  }

  // Audit Log Management
  async getAuditLogs(params?: {
    page?: number
    page_size?: number
    action?: AuditAction
    user_id?: number
    start_date?: string
    end_date?: string
    search?: string
  }): Promise<AuditLogsResponse> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())
    if (params?.action) queryParams.append('action', params.action)
    if (params?.user_id) queryParams.append('user_id', params.user_id.toString())
    if (params?.start_date) queryParams.append('start_date', params.start_date)
    if (params?.end_date) queryParams.append('end_date', params.end_date)
    if (params?.search) queryParams.append('search', params.search)

    const url = `${this.baseUrl}/audit-logs${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get<AuditLogsResponse>(url)
  }

  async exportAuditLogs(params?: {
    format?: 'csv' | 'json'
    start_date?: string
    end_date?: string
    action?: AuditAction
  }): Promise<{
    message: string
    format: string
    status: string
    estimated_completion: string
  }> {
    const queryParams = new URLSearchParams()
    
    if (params?.format) queryParams.append('format', params.format)
    if (params?.start_date) queryParams.append('start_date', params.start_date)
    if (params?.end_date) queryParams.append('end_date', params.end_date)
    if (params?.action) queryParams.append('action', params.action)

    const url = `${this.baseUrl}/audit-logs/export${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get(url)
  }

  // System Monitoring
  async getSystemHealth(): Promise<SystemHealth> {
    return await apiClient.get<SystemHealth>(`${this.baseUrl}/system/health`)
  }

  async getSystemStatistics(period?: '1h' | '24h' | '7d' | '30d'): Promise<SystemStats> {
    const queryParams = new URLSearchParams()
    if (period) queryParams.append('period', period)

    const url = `${this.baseUrl}/system/stats${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get<SystemStats>(url)
  }

  async triggerMaintenanceTask(task: 'cleanup_logs' | 'optimize_db' | 'restart_ai_models'): Promise<MaintenanceTask> {
    const queryParams = new URLSearchParams()
    queryParams.append('task', task)

    return await apiClient.post<MaintenanceTask>(`${this.baseUrl}/system/maintenance?${queryParams.toString()}`)
  }
}

// Export singleton instance
export const adminApi = new AdminService() 