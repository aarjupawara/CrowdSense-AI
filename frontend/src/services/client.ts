import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const isMockModeEnabled = (): boolean => {
  const envMock = import.meta.env.VITE_ENABLE_MOCK_MODE === 'true'
  const localMock = localStorage.getItem('crowdsense_mock_mode') === 'true'
  return envMock || localMock
}

export const setMockMode = (enabled: boolean): void => {
  localStorage.setItem('crowdsense_mock_mode', enabled ? 'true' : 'false')
  window.dispatchEvent(new Event('mock_mode_changed'))
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
})

// Attach Access Token to Requests
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('crowdsense_access_token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

let isRefreshing = false
let failedQueue: Array<{
  resolve: (token: string) => void
  reject: (err: unknown) => void
}> = []

const processQueue = (error: unknown, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error)
    } else if (token) {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

// Handle 401 & Refresh Token Rotation
apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & {
      _retry?: boolean
    }

    if (!originalRequest || error.response?.status !== 401) {
      return Promise.reject(error)
    }

    // Do not attempt refresh on login or register endpoints
    if (
      originalRequest.url?.includes('/auth/login') ||
      originalRequest.url?.includes('/auth/register') ||
      originalRequest.url?.includes('/auth/refresh')
    ) {
      return Promise.reject(error)
    }

    if (originalRequest._retry) {
      return Promise.reject(error)
    }

    const refreshToken = localStorage.getItem('crowdsense_refresh_token')
    if (!refreshToken) {
      localStorage.removeItem('crowdsense_access_token')
      localStorage.removeItem('crowdsense_refresh_token')
      localStorage.removeItem('crowdsense_user')
      window.dispatchEvent(new Event('auth_logout'))
      return Promise.reject(error)
    }

    if (isRefreshing) {
      return new Promise((resolve, reject) => {
        failedQueue.push({ resolve, reject })
      })
        .then((token) => {
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${token}`
          }
          return apiClient(originalRequest)
        })
        .catch((err) => Promise.reject(err))
    }

    originalRequest._retry = true
    isRefreshing = true

    try {
      const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
        refresh_token: refreshToken,
      })

      const { access_token, refresh_token: newRefreshToken, user } = response.data
      localStorage.setItem('crowdsense_access_token', access_token)
      if (newRefreshToken) {
        localStorage.setItem('crowdsense_refresh_token', newRefreshToken)
      }
      if (user) {
        localStorage.setItem('crowdsense_user', JSON.stringify(user))
      }

      apiClient.defaults.headers.common.Authorization = `Bearer ${access_token}`
      processQueue(null, access_token)

      if (originalRequest.headers) {
        originalRequest.headers.Authorization = `Bearer ${access_token}`
      }
      return apiClient(originalRequest)
    } catch (refreshError) {
      processQueue(refreshError, null)
      localStorage.removeItem('crowdsense_access_token')
      localStorage.removeItem('crowdsense_refresh_token')
      localStorage.removeItem('crowdsense_user')
      window.dispatchEvent(new Event('auth_logout'))
      return Promise.reject(refreshError)
    } finally {
      isRefreshing = false
    }
  }
)
