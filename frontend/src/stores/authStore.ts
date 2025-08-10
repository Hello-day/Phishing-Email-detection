/**
 * Authentication State Management Store
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginRequest, RegisterRequest, LoginResponse, PasswordChangeRequest } from '@/types/user'
import type { ApiResponse } from '@/types/api'
import { authApi } from '@/services/AuthService'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('access_token'))
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  // Getters
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin' || user.value?.role === 'super_admin')
  const isSuperAdmin = computed(() => user.value?.role === 'super_admin')
  const isSecurityAnalyst = computed(() => {
    const role = user.value?.role
    return role === 'security_analyst' || role === 'admin' || role === 'super_admin'
  })

  // Permission checks
  const canManageUsers = computed(() => isAdmin.value)
  const canManageSecurity = computed(() => isSecurityAnalyst.value)
  const canViewAuditLogs = computed(() => isAdmin.value)
  const canManageAppeals = computed(() => isAdmin.value)
  const canManageAIModels = computed(() => isAdmin.value)
  const userFullName = computed(() =>
    user.value ? `${user.value.first_name} ${user.value.last_name}` : ''
  )

  // Actions
  async function login(credentials: LoginRequest): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      const response = await authApi.login(credentials)
      
      if (response.access_token) {
        token.value = response.access_token
        localStorage.setItem('access_token', response.access_token)
        
        // Convert user info to User type
        user.value = {
          id: response.user.id,
          email: response.user.email,
          username: response.user.username,
          first_name: response.user.first_name,
          last_name: response.user.last_name,
          role: response.user.role as any,
          status: 'active' as any, // Default status
          is_active: true,
          is_verified: true,
          created_at: new Date().toISOString(),
          failed_login_attempts: 0
        }
        
        return true
      }
      return false
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Login failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function register(userData: RegisterRequest): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      await authApi.register(userData)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Registration failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function loadProfile(): Promise<void> {
    if (!token.value) return

    try {
      const profile = await authApi.getProfile()
      user.value = profile
    } catch (err: any) {
      console.error('Failed to load profile:', err)
      // If profile loading fails with auth error, logout
      if (err.response?.status === 401) {
        await logout()
      }
    }
  }

  async function updateProfile(profileData: any): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      const updatedUser = await authApi.updateProfile(profileData)
      user.value = updatedUser
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Profile update failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function changePassword(passwordData: PasswordChangeRequest): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      await authApi.changePassword(passwordData)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Password change failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function requestPasswordReset(email: string): Promise<boolean> {
    isLoading.value = true
    error.value = null

    try {
      await authApi.requestPasswordReset(email)
      return true
    } catch (err: any) {
      error.value = err.response?.data?.error?.message || 'Password reset request failed'
      return false
    } finally {
      isLoading.value = false
    }
  }

  async function logout(): Promise<void> {
    try {
      if (token.value) {
        await authApi.logout()
      }
    } catch (error) {
      console.error('Logout API call failed:', error)
    } finally {
      // Clear local state regardless of API call result
      user.value = null
      token.value = null
      localStorage.removeItem('access_token')
    }
  }

  async function verifyToken(): Promise<boolean> {
    if (!token.value) return false

    try {
      const verification = await authApi.verifyToken()
      return verification.valid
    } catch (error) {
      await logout()
      return false
    }
  }

  function clearError(): void {
    error.value = null
  }

  // Initialize authentication state
  async function initializeAuth(): Promise<void> {
    if (token.value) {
      try {
        await loadProfile()
      } catch (error) {
        console.error('Failed to initialize auth:', error)
        // If initialization fails, clear the invalid token
        await logout()
      }
    }
  }

  // Initialize auth state on store creation
  if (token.value) {
    loadProfile()
  }

  return {
    // State
    user,
    token,
    isLoading,
    error,

    // Getters
    isAuthenticated,
    isAdmin,
    isSuperAdmin,
    isSecurityAnalyst,
    userFullName,

    // Permission checks
    canManageUsers,
    canManageSecurity,
    canViewAuditLogs,
    canManageAppeals,
    canManageAIModels,

    // Actions
    login,
    register,
    loadProfile,
    updateProfile,
    changePassword,
    requestPasswordReset,
    logout,
    verifyToken,
    clearError,
    initializeAuth
  }
}) 