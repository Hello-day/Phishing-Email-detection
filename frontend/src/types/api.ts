/**
 * API response and request TypeScript type definitions
 */

export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  error?: ApiError
  message?: string
  timestamp?: string
}

export interface ApiError {
  code: number
  message: string
  type: string
  details?: Record<string, any>
}

export interface PaginatedResponse<T> {
  items: T[]
  total_count: number
  page: number
  page_size: number
  total_pages: number
}

export interface PaginationParams {
  page?: number
  page_size?: number
  search?: string
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

export interface FilterParams {
  [key: string]: string | number | boolean | undefined
}

export interface HealthCheckResponse {
  status: string
  service: string
  version: string
  timestamp: string
}

export interface RootResponse {
  message: string
  version: string
  description: string
  docs_url?: string
  api_url: string
}

// Request wrapper types
export interface RequestConfig {
  timeout?: number
  retries?: number
  headers?: Record<string, string>
}

export interface UploadProgress {
  loaded: number
  total: number
  percentage: number
}

// WebSocket message types
export interface WebSocketMessage {
  type: string
  data: any
  timestamp: string
}

export interface NotificationMessage {
  id: string
  type: 'info' | 'success' | 'warning' | 'error'
  title: string
  message: string
  duration?: number
  persistent?: boolean
  timestamp: string
}

// Error handling types
export interface ValidationError {
  field: string
  message: string
  code: string
}

export interface NetworkError {
  code: string
  message: string
  isNetworkError: boolean
  isTimeout: boolean
}

// Loading states
export interface LoadingState {
  [key: string]: boolean
}

export interface AsyncOperationState<T> {
  data: T | null
  loading: boolean
  error: string | null
  lastUpdated: string | null
} 