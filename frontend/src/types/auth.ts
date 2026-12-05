export interface UserResponse {
  id: string
  email: string
  username: string | null
  role: string
  is_active: boolean
  created_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
  user: UserResponse
}

export interface UserRegisterRequest {
  email: string
  password: string
  username?: string | null
}

export interface UserLoginRequest {
  email: string
  password: string
}

export interface UserUpdateRequest {
  username?: string | null
  email?: string | null
}
