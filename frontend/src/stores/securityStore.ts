/**
 * Security Data State Management Store
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { 
  ThreatEntry, 
  WhitelistEntry, 
  EmailAnalysisRequest, 
  EmailAnalysisResponse,
  SecurityStats,
  BlacklistAddRequest,
  ThreatLevel
} from '@/types/security'
import type { PaginationParams } from '@/types/api'
import { securityApi } from '@/services/SecurityService'

export const useSecurityStore = defineStore('security', () => {
  // State
  const blacklist = ref<ThreatEntry[]>([])
  const whitelist = ref<WhitelistEntry[]>([])
  const analysisHistory = ref<EmailAnalysisResponse[]>([])
  const securityStats = ref<SecurityStats | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  // Pagination state
  const blacklistPagination = ref({
    page: 1,
    page_size: 20,
    total_count: 0,
    search: '',
    threat_level: null as ThreatLevel | null
  })

  const whitelistPagination = ref({
    page: 1,
    page_size: 20,
    total_count: 0,
    search: ''
  })

  // Current analysis state
  const currentAnalysis = ref<EmailAnalysisResponse | null>(null)
  const isAnalyzing = ref(false)

  // Getters
  const totalThreats = computed(() => blacklist.value.length)
  const criticalThreats = computed(() => 
    blacklist.value.filter(item => item.threat_level === 'critical').length
  )
  const highThreats = computed(() => 
    blacklist.value.filter(item => item.threat_level === 'high').length
  )
  const recentAnalyses = computed(() => 
    analysisHistory.value.slice(0, 10)
  )

  // Actions - Blacklist Management
  async function fetchBlacklist(params?: Partial<PaginationParams>): Promise<void> {
    isLoading.value = true
    error.value = null

    try {
      const queryParams = {
        page: params?.page || blacklistPagination.value.page,
        page_size: params?.page_size || blacklistPagination.value.page_size,
        search: params?.search || blacklistPagination.value.search,
        threat_level: blacklistPagination.value.threat_level
      }

      const response = await securityApi.getBlacklist(queryParams)
      blacklist.value = response
      
      // Update pagination info if needed
      blacklistPagination.value.page = queryParams.page
      blacklistPagination.value.search = queryParams.search || ''
      
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Failed to fetch blacklist'
      blacklist.value = []
    } finally {
      isLoading.value = false
    }
  }

  async function addBlacklistEntry(entry: BlacklistAddRequest): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      const newEntry = await securityApi.addBlacklistEntry(entry)
      blacklist.value.unshift(newEntry)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Failed to add blacklist entry'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function deleteBlacklistEntry(entryId: number): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      await securityApi.deleteBlacklistEntry(entryId)
      blacklist.value = blacklist.value.filter(item => item.id !== entryId)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Failed to delete blacklist entry'
      return false
    } finally {
      isLoading.value = false
    }
  }

  // Actions - Whitelist Management
  async function fetchWhitelist(params?: Partial<PaginationParams>): Promise<void> {
    isLoading.value = true
    error.value = null

    try {
      const queryParams = {
        page: params?.page || whitelistPagination.value.page,
        page_size: params?.page_size || whitelistPagination.value.page_size,
        search: params?.search || whitelistPagination.value.search
      }

      const response = await securityApi.getWhitelist(queryParams)
      whitelist.value = response
      
      // Update pagination info
      whitelistPagination.value.page = queryParams.page
      whitelistPagination.value.search = queryParams.search || ''
      
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Failed to fetch whitelist'
      whitelist.value = []
    } finally {
      isLoading.value = false
    }
  }

  // Actions - Email Analysis
  async function analyzeEmail(request: EmailAnalysisRequest): Promise<EmailAnalysisResponse | null> {
    isAnalyzing.value = true
    error.value = null

    try {
      const result = await securityApi.analyzeEmail(request)
      currentAnalysis.value = result
      
      // Add to history
      analysisHistory.value.unshift(result)
      
      return result
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Email analysis failed'
      return null
    } finally {
      isAnalyzing.value = false
    }
  }

  async function fetchAnalysisHistory(): Promise<void> {
    isLoading.value = true
    error.value = null

    try {
      const response = await securityApi.getAnalysisHistory()
      analysisHistory.value = response.analyses
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Failed to fetch analysis history'
    } finally {
      isLoading.value = false
    }
  }

  // Actions - Security Stats
  async function fetchSecurityStats(): Promise<void> {
    try {
      const stats = await securityApi.getSecurityStats()
      securityStats.value = stats
    } catch (err: any) {
      console.error('Failed to fetch security stats:', err)
    }
  }

  // Utility Actions
  function clearCurrentAnalysis(): void {
    currentAnalysis.value = null
  }

  function clearError(): void {
    error.value = null
  }

  function updateBlacklistPagination(updates: Partial<typeof blacklistPagination.value>): void {
    Object.assign(blacklistPagination.value, updates)
  }

  function updateWhitelistPagination(updates: Partial<typeof whitelistPagination.value>): void {
    Object.assign(whitelistPagination.value, updates)
  }

  return {
    // State
    blacklist,
    whitelist,
    analysisHistory,
    securityStats,
    isLoading,
    error,
    blacklistPagination,
    whitelistPagination,
    currentAnalysis,
    isAnalyzing,

    // Getters
    totalThreats,
    criticalThreats,
    highThreats,
    recentAnalyses,

    // Actions
    fetchBlacklist,
    addBlacklistEntry,
    deleteBlacklistEntry,
    fetchWhitelist,
    analyzeEmail,
    fetchAnalysisHistory,
    fetchSecurityStats,
    clearCurrentAnalysis,
    clearError,
    updateBlacklistPagination,
    updateWhitelistPagination
  }
}) 