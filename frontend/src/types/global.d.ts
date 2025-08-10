/**
 * Global type declarations for Intelligent Security Center
 * Defines window augmentations and global utilities
 */

// Augment window object with global methods
declare global {
  interface Window {
    showToast?: (type: 'success' | 'error' | 'warning' | 'info', message: string) => void
    showGlobalError?: (error: string) => void
    setGlobalLoading?: (loading: boolean) => void
  }
}

// Vue module augmentations
declare module 'vue' {
  interface ComponentCustomProperties {
    $appName: string
    $appVersion: string
    $debug: boolean
  }
}

// Router meta type augmentation
declare module 'vue-router' {
  interface RouteMeta {
    title?: string
    layout?: string
    requiresAuth?: boolean
    requiresAdmin?: boolean
  }
}

// Environment variables
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_APP_TITLE: string
  readonly VITE_APP_VERSION: string
  readonly VITE_DEBUG: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

// API Response types
export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  error?: {
    code: string
    message: string
    details?: any
  }
  timestamp: string
}

export interface PaginatedResponse<T = any> {
  items: T[]
  total_count: number
  page: number
  page_size: number
  has_next: boolean
  has_previous: boolean
}

// Common utility types
export type Nullable<T> = T | null
export type Optional<T> = T | undefined
export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P]
}

// Event handler types
export type EventHandler<T = Event> = (event: T) => void
export type AsyncEventHandler<T = Event> = (event: T) => Promise<void>

// Component prop types
export interface BaseComponentProps {
  id?: string
  className?: string
  style?: Record<string, string>
}

// Loading states
export interface LoadingState {
  isLoading: boolean
  error: string | null
  lastUpdated: Date | null
}

// Form validation types
export interface ValidationRule {
  required?: boolean
  minLength?: number
  maxLength?: number
  pattern?: RegExp
  custom?: (value: any) => boolean | string
}

export interface FormField {
  value: any
  error: string | null
  touched: boolean
  rules?: ValidationRule[]
}

// Toast notification types
export interface ToastNotification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title?: string
  message: string
  duration?: number
  actions?: ToastAction[]
}

export interface ToastAction {
  label: string
  action: () => void
  style?: 'primary' | 'secondary' | 'danger'
}

// Theme and styling types
export type ThemeColor = 'primary' | 'secondary' | 'success' | 'danger' | 'warning' | 'info' | 'light' | 'dark'
export type ButtonVariant = 'solid' | 'outline' | 'ghost' | 'link'
export type Size = 'xs' | 'sm' | 'md' | 'lg' | 'xl'

// Data table types
export interface TableColumn<T = any> {
  key: keyof T
  label: string
  sortable?: boolean
  filterable?: boolean
  width?: string
  render?: (value: any, row: T) => string
}

export interface TableSort {
  key: string
  direction: 'asc' | 'desc'
}

export interface TableFilter {
  key: string
  value: any
  operator?: 'eq' | 'ne' | 'gt' | 'gte' | 'lt' | 'lte' | 'contains' | 'startsWith' | 'endsWith'
}

// File upload types
export interface FileUpload {
  file: File
  progress: number
  status: 'pending' | 'uploading' | 'completed' | 'error'
  error?: string
  url?: string
}

// Chart and visualization types
export interface ChartDataPoint {
  x: string | number | Date
  y: number
  label?: string
}

export interface ChartSeries {
  name: string
  data: ChartDataPoint[]
  color?: string
}

// Security and permission types
export type Permission = 
  | 'read_users'
  | 'write_users'
  | 'delete_users'
  | 'read_admin'
  | 'write_admin'
  | 'read_audit'
  | 'write_security_policy'
  | 'emergency_stop'

export interface PermissionCheck {
  permission: Permission
  resource?: string
  context?: Record<string, any>
}

// AI Model types
export interface ModelStatus {
  id: string
  name: string
  status: 'online' | 'offline' | 'maintenance' | 'error'
  lastHealthCheck: Date
  version: string
  performance: {
    averageLatency: number
    successRate: number
    throughput: number
  }
}

// Error types
export class ApplicationError extends Error {
  constructor(
    message: string,
    public code: string,
    public statusCode?: number,
    public details?: any
  ) {
    super(message)
    this.name = 'ApplicationError'
  }
}

export class ValidationError extends ApplicationError {
  constructor(message: string, public field?: string, details?: any) {
    super(message, 'VALIDATION_ERROR', 400, details)
    this.name = 'ValidationError'
  }
}

export class AuthenticationError extends ApplicationError {
  constructor(message: string = 'Authentication required') {
    super(message, 'AUTH_ERROR', 401)
    this.name = 'AuthenticationError'
  }
}

export class AuthorizationError extends ApplicationError {
  constructor(message: string = 'Access denied') {
    super(message, 'AUTHZ_ERROR', 403)
    this.name = 'AuthorizationError'
  }
}

// Export everything to make it available globally
export {} 