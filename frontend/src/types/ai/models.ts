/**
 * AI model types and interfaces
 */

export interface AIModelConfig {
  id: number
  name: string
  display_name: string
  description?: string
  model_type: ModelType
  version: string
  model_path?: string
  config_path?: string
  tokenizer_path?: string
  parameters?: Record<string, any>
  hardware_requirements?: Record<string, any>
  status: ModelStatus
  is_enabled: boolean
  is_default: boolean
  last_health_check?: string
  average_response_time_ms?: number
  success_rate?: number
  throughput_per_hour?: number
  memory_usage_mb?: number
  gpu_memory_usage_mb?: number
  cpu_usage_percent?: number
  max_concurrent_requests: number
  current_load: number
  priority: number
  created_at: string
  updated_at: string
}

export interface ModelPerformance {
  average_latency: number
  success_rate: number
  error_rate: number
  throughput: number
}

export interface ModelStatus {
  local_model: {
    available: boolean
    version: string
    last_health_check: string
    performance: ModelPerformance
  }
  api_model: {
    available: boolean
    provider: string
    rate_limit_remaining: number
    monthly_usage: number
    last_response: string
  }
}

export interface LocalModelConfig {
  model_path: string
  endpoint?: string
  timeout: number
  batch_size: number
  confidence_threshold: number
}

export interface APIModelConfig {
  provider: 'openai' | 'anthropic' | 'azure' | 'custom'
  api_key: string
  endpoint: string
  model: string
  max_tokens: number
  temperature: number
  timeout: number
}

export interface ModelConfiguration {
  id: string
  name: string
  type: 'LOCAL' | 'API'
  enabled: boolean
  priority: number
  config: LocalModelConfig | APIModelConfig
  created_at: string
  updated_at: string
}

export interface ModelDeployment {
  id: number
  model_config_id: number
  version: string
  deployment_type: string
  status: string
  started_at: string
  completed_at?: string
  deployed_by_user_id: number
  configuration_snapshot?: Record<string, any>
  changes_summary?: string
  rollback_plan?: string
  pre_deployment_tests?: Record<string, any>
  post_deployment_validation?: Record<string, any>
  monitoring_enabled: boolean
  alert_thresholds?: Record<string, any>
  baseline_metrics?: Record<string, any>
  can_rollback: boolean
  previous_deployment_id?: number
  rollback_reason?: string
}

export interface SystemStatus {
  ai_models_available: boolean
  models_status: Record<string, any>
  system_load: Record<string, any>
  performance_metrics: Record<string, any>
}

export interface ModelPerformanceAnalysis {
  performance_summary: PerformanceSummary
  optimization_recommendations: string[]
  system_health: string
}

export interface PerformanceSummary {
  total_requests?: number
  detection?: DetectionPerformance
  explanation?: ExplanationPerformance
  accuracy?: AccuracyMetrics
  baseline_comparison?: Record<string, BaselineMetric>
  message?: string
}

export interface DetectionPerformance {
  success_rate?: number
  avg_processing_time?: number
  avg_confidence?: number
  error_count?: number
  message?: string
}

export interface ExplanationPerformance {
  success_rate?: number
  avg_processing_time?: number
  avg_quality_score?: number
  avg_token_count?: number
  error_count?: number
  message?: string
}

export interface AccuracyMetrics {
  accuracy?: number
  precision?: number
  recall?: number
  f1_score?: number
  total_predictions?: number
}

export interface BaselineMetric {
  current?: number
  baseline?: number
  meets_baseline?: boolean
}

export enum ModelType {
  DETECTION = 'detection',
  EXPLANATION = 'explanation',
  PREPROCESSING = 'preprocessing',
  POSTPROCESSING = 'postprocessing'
}

export enum ModelStatus {
  LOADING = 'loading',
  READY = 'ready',
  ERROR = 'error',
  UPDATING = 'updating',
  DISABLED = 'disabled',
  RETIRED = 'retired'
} 