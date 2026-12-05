import { apiClient, isMockModeEnabled } from './client'
import { MOCK_PROFILE } from './mockData'
import type {
  PersonalComfortProfile,
  ProfilePatchRequest,
  ProfileSummaryResponse,
} from '../types/profile'

export const profilesApi = {
  async getProfile(userId: string): Promise<PersonalComfortProfile> {
    if (isMockModeEnabled()) {
      const stored = localStorage.getItem('crowdsense_profile')
      if (stored) return JSON.parse(stored)
      return { ...MOCK_PROFILE, user_id: userId }
    }
    const response = await apiClient.get<PersonalComfortProfile>(`/profiles/${userId}`)
    return response.data
  },

  async updateProfile(userId: string, profile: PersonalComfortProfile): Promise<PersonalComfortProfile> {
    if (isMockModeEnabled()) {
      localStorage.setItem('crowdsense_profile', JSON.stringify(profile))
      return profile
    }
    const response = await apiClient.put<PersonalComfortProfile>(`/profiles/${userId}`, profile)
    return response.data
  },

  async patchProfile(userId: string, updates: ProfilePatchRequest): Promise<PersonalComfortProfile> {
    if (isMockModeEnabled()) {
      const current = await this.getProfile(userId)
      const merged = { ...current, ...updates, updated_at: new Date().toISOString() }
      localStorage.setItem('crowdsense_profile', JSON.stringify(merged))
      return merged
    }
    const response = await apiClient.patch<PersonalComfortProfile>(`/profiles/${userId}`, updates)
    return response.data
  },

  async getSummary(userId: string): Promise<ProfileSummaryResponse> {
    if (isMockModeEnabled()) {
      return {
        user_id: userId,
        is_complete: true,
        summary:
          'Prefers calm, moderate environments with standard physical distance. Most comfortable during morning hours.',
        core_traits: {
          crowd_tolerance: 'Moderate Tolerance',
          noise_tolerance: 'Moderate Noise',
          space_buffer: 'Normal Buffer (1m)',
        },
      }
    }
    const response = await apiClient.get<ProfileSummaryResponse>(`/profiles/${userId}/summary`)
    return response.data
  },
}
