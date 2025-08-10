/**
 * Audit trail TypeScript type definitions
 */

export interface AuditLog {
  id: number
  timestamp: string
  user_email?: string
  user_role?: string
  action: string
  entity_type?: string
  entity_id?: string
  details: Record<string, any>
  ip_address?: string
  user_agent?: string
}

export interface AuditLogsResponse {
  logs: AuditLog[]
  total_count: number
  page: number
  page_size: number
}

export interface AuditLogFilters {
  action?: AuditAction
  user_id?: number
  start_date?: string
  end_date?: string
  search?: string
}

export interface SystemHealth {
  status: string
  services: Record<string, string>
  database: DatabaseHealth
  ai_models: AIModelsHealth
  performance: PerformanceMetrics
  alerts: Alert[]
}

export interface DatabaseHealth {
  status: string
  connection?: string
  response_time?: string
  error?: string
}

export interface AIModelsHealth {
  status: string
  detection_model?: string
  explanation_model?: string
  last_check?: string
}

export interface PerformanceMetrics {
  cpu_usage?: string
  memory_usage?: string
  disk_usage?: string
  response_time?: string
}

export interface Alert {
  type: string
  message: string
  severity?: 'info' | 'warning' | 'error' | 'critical'
  timestamp?: string
}

export interface SystemStats {
  period: string
  start_time: string
  end_time: string
  user_activity: number
  email_analyses: number
  security_events: number
  system_uptime: string
  performance: {
    avg_response_time: string
    requests_per_hour: number
    error_rate: string
  }
}

export interface MaintenanceTask {
  task: string
  description: string
  status: string
  estimated_duration: string
}

export enum AuditAction {
  // Authentication actions
  USER_LOGIN = 'user_login',
  USER_LOGOUT = 'user_logout',
  PASSWORD_CHANGE = 'password_change',
  PASSWORD_RESET_REQUEST = 'password_reset_request',
  
  // User management actions
  USER_CREATE = 'user_create',
  USER_UPDATE = 'user_update',
  USER_DELETE = 'user_delete',
  PROFILE_UPDATE = 'profile_update',
  ROLE_CHANGE = 'role_change',
  ACCOUNT_STATUS_CHANGE = 'account_status_change',
  
  // Security actions
  EMAIL_ANALYSIS = 'email_analysis',
  BLACKLIST_ADD = 'blacklist_add',
  BLACKLIST_REMOVE = 'blacklist_remove',
  WHITELIST_ADD = 'whitelist_add',
  WHITELIST_REMOVE = 'whitelist_remove',
  
  // Appeal actions
  APPEAL_SUBMIT = 'appeal_submit',
  APPEAL_PROCESS = 'appeal_process',
  
  // System actions
  SYSTEM_MAINTENANCE = 'system_maintenance',
  AUDIT_LOG_EXPORT = 'audit_log_export',
  
  // Data actions
  VIEW_DATA = 'view_data',
  EXPORT_DATA = 'export_data',
  SEARCH_DATA = 'search_data'
} 