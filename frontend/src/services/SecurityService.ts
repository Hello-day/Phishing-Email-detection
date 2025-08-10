/**
 * Security Management API Service
 */

import { apiClient } from './ApiClient'
import type { 
  ThreatEntry,
  WhitelistEntry,
  EmailAnalysisRequest,
  EmailAnalysisResponse,
  SecurityStats,
  BlacklistAddRequest,
  ThreatLevel
} from '@/types/security'
import type { 
  AppealRequest,
  AppealResponse
} from '@/types/appeal'
import type { PaginationParams } from '@/types/api'

export class SecurityService {
  private readonly baseUrl = '/security'
  private readonly analysisUrl = '/analysis'

  // Blacklist Management
  async getBlacklist(params?: {
    page?: number
    page_size?: number
    search?: string
    threat_level?: ThreatLevel | null
  }): Promise<ThreatEntry[]> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())
    if (params?.search) queryParams.append('search', params.search)
    if (params?.threat_level) queryParams.append('threat_level', params.threat_level)

    const url = `${this.baseUrl}/blacklist${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get<ThreatEntry[]>(url)
  }

  async addBlacklistEntry(entry: BlacklistAddRequest): Promise<ThreatEntry> {
    return await apiClient.post<ThreatEntry>(`${this.baseUrl}/blacklist`, entry)
  }

  async deleteBlacklistEntry(entryId: number): Promise<{ message: string }> {
    return await apiClient.delete(`${this.baseUrl}/blacklist/${entryId}`)
  }

  // Whitelist Management
  async getWhitelist(params?: {
    page?: number
    page_size?: number
    search?: string
  }): Promise<WhitelistEntry[]> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())
    if (params?.search) queryParams.append('search', params.search)

    const url = `${this.baseUrl}/whitelist${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get<WhitelistEntry[]>(url)
  }

  // Email Analysis
  async analyzeEmail(request: EmailAnalysisRequest): Promise<EmailAnalysisResponse> {
    return await apiClient.post<EmailAnalysisResponse>(`${this.analysisUrl}/analyze`, request)
  }

  async getAnalysisHistory(params?: {
    page?: number
    page_size?: number
  }): Promise<{
    analyses: EmailAnalysisResponse[]
    total_count: number
    page: number
    page_size: number
  }> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())

    const url = `${this.analysisUrl}/history${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get(url)
  }

  async getSystemStatus(): Promise<{
    ai_models_available: boolean
    models_status: Record<string, any>
    system_load: Record<string, any>
    performance_metrics: Record<string, any>
  }> {
    return await apiClient.get(`${this.analysisUrl}/status`)
  }

  async getModelsPerformance(): Promise<{
    performance_summary: any
    optimization_recommendations: string[]
    system_health: string
  }> {
    return await apiClient.get(`${this.analysisUrl}/models/performance`)
  }

  // Appeals Management
  async submitAppeal(request: AppealRequest): Promise<{
    message: string
    appeal_id: string
    status: string
    estimated_review_time: string
  }> {
    return await apiClient.post(`${this.baseUrl}/appeals`, request)
  }

  async getMyAppeals(): Promise<AppealResponse[]> {
    return await apiClient.get<AppealResponse[]>(`${this.baseUrl}/appeals/my`)
  }

  // Security Statistics
  async getSecurityStats(): Promise<SecurityStats> {
    return await apiClient.get<SecurityStats>(`${this.baseUrl}/stats`)
  }
}

// Export singleton instance
export const securityApi = new SecurityService() 