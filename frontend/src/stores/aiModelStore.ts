/**
 * AI Model Management Store
 * Handles AI model configuration, monitoring, and orchestration
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { 
  AIModelConfig,
  ModelStatus,
  ModelPerformance,
  ModelConfiguration,
  ModelDeployment,
  SystemStatus,
  ModelPerformanceAnalysis
} from '@/types/ai/models'
import { AdminService } from '@/services/AdminService'
import { useAuthStore } from './authStore'

export const useAIModelStore = defineStore('aiModel', () => {
  // State
  const models = ref<AIModelConfig[]>([])
  const activeModels = ref<AIModelConfig[]>([])
  const modelStatus = ref<ModelStatus | null>(null)
  const systemStatus = ref<SystemStatus | null>(null)
  const performanceAnalysis = ref<ModelPerformanceAnalysis | null>(null)
  const deployments = ref<ModelDeployment[]>([])
  const currentModel = ref<AIModelConfig | null>(null)
  const isLoading = ref(false)
  const isDeploying = ref(false)
  const error = ref<string | null>(null)

  // Configuration state
  const modelConfigurations = ref<ModelConfiguration[]>([])
  const selectedConfiguration = ref<ModelConfiguration | null>(null)

  // Services
  const adminService = new AdminService()
  const authStore = useAuthStore()

  // Getters
  const canManageModels = computed(() => authStore.isAdmin)
  const totalModels = computed(() => models.value.length)
  const enabledModels = computed(() => models.value.filter(model => model.is_enabled))
  const disabledModels = computed(() => models.value.filter(model => !model.is_enabled))
  
  const modelsByType = computed(() => {
    const grouped: Record<string, AIModelConfig[]> = {}
    models.value.forEach(model => {
      const type = model.model_type
      if (!grouped[type]) grouped[type] = []
      grouped[type].push(model)
    })
    return grouped
  })

  const averagePerformance = computed(() => {
    if (models.value.length === 0) return null
    
    const totalResponseTime = models.value.reduce((sum, model) => 
      sum + (model.average_response_time_ms || 0), 0)
    const totalSuccessRate = models.value.reduce((sum, model) => 
      sum + (model.success_rate || 0), 0)
    
    return {
      averageResponseTime: totalResponseTime / models.value.length,
      averageSuccessRate: totalSuccessRate / models.value.length
    }
  })

  const systemHealth = computed(() => {
    if (!systemStatus.value) return 'unknown'
    
    const healthyModels = models.value.filter(model => 
      model.status === 'ready' && model.is_enabled
    ).length
    
    const totalEnabledModels = enabledModels.value.length
    
    if (totalEnabledModels === 0) return 'no-models'
    if (healthyModels === totalEnabledModels) return 'healthy'
    if (healthyModels > totalEnabledModels * 0.5) return 'degraded'
    return 'critical'
  })

  // Actions
  const fetchModels = async (): Promise<void> => {
    if (!canManageModels.value) return

    isLoading.value = true
    error.value = null

    try {
      const response = await adminService.getAIModels()
      models.value = response.models || []
      activeModels.value = models.value.filter(model => model.is_enabled)
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch AI models'
    } finally {
      isLoading.value = false
    }
  }

  const fetchModelStatus = async (): Promise<void> => {
    try {
      const status = await adminService.getModelStatus()
      modelStatus.value = status
    } catch (err: any) {
      console.error('Failed to fetch model status:', err)
    }
  }

  const fetchSystemStatus = async (): Promise<void> => {
    try {
      const status = await adminService.getSystemStatus()
      systemStatus.value = status
    } catch (err: any) {
      console.error('Failed to fetch system status:', err)
    }
  }

  const fetchPerformanceAnalysis = async (): Promise<void> => {
    if (!canManageModels.value) return

    try {
      const analysis = await adminService.getModelPerformanceAnalysis()
      performanceAnalysis.value = analysis
    } catch (err: any) {
      console.error('Failed to fetch performance analysis:', err)
    }
  }

  const createModel = async (modelData: Partial<AIModelConfig>): Promise<boolean> => {
    if (!canManageModels.value) return false

    isLoading.value = true
    error.value = null

    try {
      const newModel = await adminService.createAIModel(modelData)
      models.value.push(newModel)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to create AI model'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const updateModel = async (modelId: number, updates: Partial<AIModelConfig>): Promise<boolean> => {
    if (!canManageModels.value) return false

    isLoading.value = true
    error.value = null

    try {
      const updatedModel = await adminService.updateAIModel(modelId, updates)
      const index = models.value.findIndex(model => model.id === modelId)
      if (index !== -1) {
        models.value[index] = updatedModel
      }
      return true
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to update AI model'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const deleteModel = async (modelId: number): Promise<boolean> => {
    if (!canManageModels.value) return false

    isLoading.value = true
    error.value = null

    try {
      await adminService.deleteAIModel(modelId)
      models.value = models.value.filter(model => model.id !== modelId)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to delete AI model'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const enableModel = async (modelId: number): Promise<boolean> => {
    return await updateModel(modelId, { is_enabled: true })
  }

  const disableModel = async (modelId: number): Promise<boolean> => {
    return await updateModel(modelId, { is_enabled: false })
  }

  const testModel = async (modelId: number, testData?: any): Promise<any> => {
    if (!canManageModels.value) return null

    try {
      const result = await adminService.testAIModel(modelId, testData)
      return result
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to test AI model'
      return null
    }
  }

  const deployModel = async (modelId: number, deploymentConfig?: any): Promise<boolean> => {
    if (!canManageModels.value) return false

    isDeploying.value = true
    error.value = null

    try {
      const deployment = await adminService.deployAIModel(modelId, deploymentConfig)
      deployments.value.push(deployment)
      
      // Update model status
      await fetchModels()
      await fetchModelStatus()
      
      return true
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to deploy AI model'
      return false
    } finally {
      isDeploying.value = false
    }
  }

  const rollbackDeployment = async (deploymentId: number): Promise<boolean> => {
    if (!canManageModels.value) return false

    isDeploying.value = true
    error.value = null

    try {
      await adminService.rollbackModelDeployment(deploymentId)
      
      // Refresh data
      await fetchModels()
      await fetchModelStatus()
      
      return true
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to rollback deployment'
      return false
    } finally {
      isDeploying.value = false
    }
  }

  const getModelById = async (modelId: number): Promise<AIModelConfig | null> => {
    try {
      const model = await adminService.getAIModelById(modelId)
      currentModel.value = model
      return model
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to fetch model details'
      return null
    }
  }

  const refreshModelHealth = async (): Promise<void> => {
    await Promise.all([
      fetchModelStatus(),
      fetchSystemStatus(),
      fetchPerformanceAnalysis()
    ])
  }

  const clearError = (): void => {
    error.value = null
  }

  const resetStore = (): void => {
    models.value = []
    activeModels.value = []
    modelStatus.value = null
    systemStatus.value = null
    performanceAnalysis.value = null
    deployments.value = []
    currentModel.value = null
    modelConfigurations.value = []
    selectedConfiguration.value = null
    error.value = null
  }

  return {
    // State
    models,
    activeModels,
    modelStatus,
    systemStatus,
    performanceAnalysis,
    deployments,
    currentModel,
    isLoading,
    isDeploying,
    error,
    modelConfigurations,
    selectedConfiguration,

    // Getters
    canManageModels,
    totalModels,
    enabledModels,
    disabledModels,
    modelsByType,
    averagePerformance,
    systemHealth,

    // Actions
    fetchModels,
    fetchModelStatus,
    fetchSystemStatus,
    fetchPerformanceAnalysis,
    createModel,
    updateModel,
    deleteModel,
    enableModel,
    disableModel,
    testModel,
    deployModel,
    rollbackDeployment,
    getModelById,
    refreshModelHealth,
    clearError,
    resetStore
  }
})
