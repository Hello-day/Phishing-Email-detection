/**
 * Authentication API Service
 */

import { apiClient } from './ApiClient'
import type { 
  LoginRequest, 
  RegisterRequest, 
  LoginResponse, 
  User,
  PasswordChangeRequest,
  PasswordResetRequest,
  UserUpdate
} from '@/types/user'

export class AuthService {
  private readonly baseUrl = '/auth'

  async login(credentials: LoginRequest): Promise<LoginResponse> {
    const formData = new FormData()
    formData.append('username', credentials.username)
    formData.append('password', credentials.password)
    
    return await apiClient.post<LoginResponse>(`${this.baseUrl}/login`, formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    })
  }

  async register(userData: RegisterRequest): Promise<{ message: string; user_id: number; email: string; status: string }> {
    return await apiClient.post(`${this.baseUrl}/register`, userData)
  }

  async getProfile(): Promise<User> {
    return await apiClient.get<User>(`${this.baseUrl}/profile`)
  }

  async updateProfile(profileData: UserUpdate): Promise<User> {
    return await apiClient.put<User>(`${this.baseUrl}/profile`, profileData)
  }

  async changePassword(passwordData: PasswordChangeRequest): Promise<{ message: string }> {
    return await apiClient.post(`${this.baseUrl}/password/change`, passwordData)
  }

  async requestPasswordReset(email: string): Promise<{ message: string }> {
    const resetData: PasswordResetRequest = { email }
    return await apiClient.post(`${this.baseUrl}/password/reset`, resetData)
  }

  async logout(): Promise<{ message: string }> {
    return await apiClient.post(`${this.baseUrl}/logout`)
  }

  async verifyToken(): Promise<{ valid: boolean; user: any }> {
    return await apiClient.get(`${this.baseUrl}/verify`)
  }
}

// Export singleton instance
export const authApi = new AuthService() 