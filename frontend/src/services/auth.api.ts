import { apiClient, isMockModeEnabled } from './client'
import type {
  TokenResponse,
  UserLoginRequest,
  UserRegisterRequest,
  UserResponse,
  UserUpdateRequest,
} from '../types/auth'

export const authApi = {
  async register(data: UserRegisterRequest): Promise<TokenResponse> {
    if (isMockModeEnabled()) {
      return {
        access_token: 'mock-access-token-' + Date.now(),
        refresh_token: 'mock-refresh-token-' + Date.now(),
        token_type: 'Bearer',
        expires_in: 900,
        user: {
          id: 'mock-user-1234',
          email: data.email,
          username: data.username || data.email.split('@')[0],
          role: 'user',
          is_active: true,
          created_at: new Date().toISOString(),
        },
      }
    }
    const response = await apiClient.post<TokenResponse>('/auth/register', data)
    return response.data
  },

  async login(data: UserLoginRequest): Promise<TokenResponse> {
    if (isMockModeEnabled()) {
      return {
        access_token: 'mock-access-token-' + Date.now(),
        refresh_token: 'mock-refresh-token-' + Date.now(),
        token_type: 'Bearer',
        expires_in: 900,
        user: {
          id: 'mock-user-1234',
          email: data.email,
          username: data.email.split('@')[0],
          role: 'user',
          is_active: true,
          created_at: new Date().toISOString(),
        },
      }
    }
    const response = await apiClient.post<TokenResponse>('/auth/login', data)
    return response.data
  },

  async getMe(): Promise<UserResponse> {
    if (isMockModeEnabled()) {
      const stored = localStorage.getItem('crowdsense_user')
      if (stored) return JSON.parse(stored)
      return {
        id: 'mock-user-1234',
        email: 'demo@crowdsense.ai',
        username: 'crowd_explorer',
        role: 'user',
        is_active: true,
        created_at: new Date().toISOString(),
      }
    }
    const response = await apiClient.get<UserResponse>('/auth/me')
    return response.data
  },

  async updateMe(data: UserUpdateRequest): Promise<UserResponse> {
    if (isMockModeEnabled()) {
      const stored = localStorage.getItem('crowdsense_user')
      const current = stored ? JSON.parse(stored) : {}
      const updated = { ...current, ...data }
      localStorage.setItem('crowdsense_user', JSON.stringify(updated))
      return updated
    }
    const response = await apiClient.patch<UserResponse>('/auth/me', data)
    return response.data
  },

  async logout(refreshToken: string): Promise<void> {
    if (isMockModeEnabled()) return
    await apiClient.post('/auth/logout', { refresh_token: refreshToken })
  },

  async deleteAccount(): Promise<void> {
    if (isMockModeEnabled()) return
    await apiClient.delete('/auth/me')
  },
}
