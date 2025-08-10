/**
 * User Management API Service
 */

import { apiClient } from './ApiClient'
import type { 
  User,
  UserUpdate,
  UserRoleUpdate,
  UserStatusUpdate,
  UserStats,
  UsersListResponse,
  UserRole,
  UserStatus
} from '@/types/user'

export class UserService {
  private readonly baseUrl = '/users'

  // User Profile Management
  async getMyProfile(): Promise<User> {
    return await apiClient.get<User>(`${this.baseUrl}/profile`)
  }

  async updateMyProfile(profileData: UserUpdate): Promise<User> {
    return await apiClient.put<User>(`${this.baseUrl}/profile`, profileData)
  }

  // Admin User Management
  async listUsers(params?: {
    page?: number
    page_size?: number
    search?: string
    role?: UserRole
    status?: UserStatus
    is_active?: boolean
  }): Promise<UsersListResponse> {
    const queryParams = new URLSearchParams()
    
    if (params?.page) queryParams.append('page', params.page.toString())
    if (params?.page_size) queryParams.append('page_size', params.page_size.toString())
    if (params?.search) queryParams.append('search', params.search)
    if (params?.role) queryParams.append('role', params.role)
    if (params?.status) queryParams.append('status', params.status)
    if (params?.is_active !== undefined) queryParams.append('is_active', params.is_active.toString())

    const url = `${this.baseUrl}/list${queryParams.toString() ? '?' + queryParams.toString() : ''}`
    return await apiClient.get<UsersListResponse>(url)
  }

  async getUserById(userId: number): Promise<User> {
    return await apiClient.get<User>(`${this.baseUrl}/${userId}`)
  }

  async updateUserRole(userId: number, roleUpdate: UserRoleUpdate): Promise<User> {
    return await apiClient.put<User>(`${this.baseUrl}/${userId}/role`, roleUpdate)
  }

  async updateUserStatus(userId: number, statusUpdate: UserStatusUpdate): Promise<User> {
    return await apiClient.put<User>(`${this.baseUrl}/${userId}/status`, statusUpdate)
  }

  async deleteUser(userId: number): Promise<{ message: string }> {
    return await apiClient.delete(`${this.baseUrl}/${userId}`)
  }

  // User Statistics
  async getUserStats(): Promise<UserStats> {
    return await apiClient.get<UserStats>(`${this.baseUrl}/stats/overview`)
  }
}

// Export singleton instance
export const userApi = new UserService() 