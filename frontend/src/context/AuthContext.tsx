import React, { createContext, useContext, useEffect, useState } from 'react'
import { authApi } from '../services/auth.api'
import type {
  UserLoginRequest,
  UserRegisterRequest,
  UserResponse,
  UserUpdateRequest,
} from '../types/auth'

interface AuthContextType {
  user: UserResponse | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (data: UserLoginRequest) => Promise<void>
  register: (data: UserRegisterRequest) => Promise<void>
  logout: () => Promise<void>
  updateProfile: (data: UserUpdateRequest) => Promise<void>
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserResponse | null>(null)
  const [isLoading, setIsLoading] = useState<boolean>(true)

  const refreshUser = async () => {
    try {
      const token = localStorage.getItem('crowdsense_access_token')
      if (!token) {
        setUser(null)
        setIsLoading(false)
        return
      }
      const userData = await authApi.getMe()
      setUser(userData)
      localStorage.setItem('crowdsense_user', JSON.stringify(userData))
    } catch {
      setUser(null)
      localStorage.removeItem('crowdsense_access_token')
      localStorage.removeItem('crowdsense_refresh_token')
      localStorage.removeItem('crowdsense_user')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    refreshUser()

    const handleLogout = () => {
      setUser(null)
    }
    window.addEventListener('auth_logout', handleLogout)
    return () => window.removeEventListener('auth_logout', handleLogout)
  }, [])

  const login = async (data: UserLoginRequest) => {
    const res = await authApi.login(data)
    localStorage.setItem('crowdsense_access_token', res.access_token)
    localStorage.setItem('crowdsense_refresh_token', res.refresh_token)
    localStorage.setItem('crowdsense_user', JSON.stringify(res.user))
    setUser(res.user)
  }

  const register = async (data: UserRegisterRequest) => {
    const res = await authApi.register(data)
    localStorage.setItem('crowdsense_access_token', res.access_token)
    localStorage.setItem('crowdsense_refresh_token', res.refresh_token)
    localStorage.setItem('crowdsense_user', JSON.stringify(res.user))
    setUser(res.user)
  }

  const logout = async () => {
    const refreshToken = localStorage.getItem('crowdsense_refresh_token')
    if (refreshToken) {
      try {
        await authApi.logout(refreshToken)
      } catch {
        // ignore error on logout
      }
    }
    localStorage.removeItem('crowdsense_access_token')
    localStorage.removeItem('crowdsense_refresh_token')
    localStorage.removeItem('crowdsense_user')
    setUser(null)
  }

  const updateProfile = async (data: UserUpdateRequest) => {
    const updated = await authApi.updateMe(data)
    setUser(updated)
    localStorage.setItem('crowdsense_user', JSON.stringify(updated))
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        updateProfile,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
