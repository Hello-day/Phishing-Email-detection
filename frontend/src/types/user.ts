/**
 * User-related TypeScript type definitions
 */

export interface User {
  id: number
  email: string
  username: string
  first_name: string
  last_name: string
  role: UserRole
  status: UserStatus
  is_active: boolean
  is_verified: boolean
  department?: string
  created_at: string
  last_login?: string
  failed_login_attempts: number
}

export interface UserProfile extends User {
  phone?: string
  full_name: string
}

export interface LoginRequest {
  username: string // Can be email or username
  password: string
}

export interface RegisterRequest {
  email: string
  username: string
  password: string
  first_name: string
  last_name: string
  department?: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: UserInfo
}

export interface UserInfo {
  id: number
  email: string
  username: string
  role: string
  first_name: string
  last_name: string
}

export interface PasswordChangeRequest {
  current_password: string
  new_password: string
}

export interface PasswordResetRequest {
  email: string
}

export interface UserUpdate {
  first_name?: string
  last_name?: string
  department?: string
  phone?: string
}

export interface UserRoleUpdate {
  role: UserRole
  reason: string
}

export interface UserStatusUpdate {
  status: UserStatus
  is_active: boolean
  reason: string
}

export interface UserStats {
  total_users: number
  active_users: number
  inactive_users: number
  role_distribution: Record<string, number>
  status_distribution: Record<string, number>
}

export interface UsersListResponse {
  users: User[]
  total_count: number
  page: number
  page_size: number
}

export enum UserRole {
  USER = 'user',
  ADMIN = 'admin',
  SUPER_ADMIN = 'super_admin'
}

export enum UserStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  SUSPENDED = 'suspended',
  PENDING_VERIFICATION = 'pending_verification'
} 