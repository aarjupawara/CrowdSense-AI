import { apiClient, isMockModeEnabled } from './client'
import { MOCK_PROFILE } from './mockData'
import type {
  OnboardingChatRequest,
  OnboardingChatResponse,
  OnboardingCompleteResponse,
  OnboardingStartRequest,
  OnboardingStartResponse,
} from '../types/onboarding'

export const onboardingApi = {
  async start(data: OnboardingStartRequest = {}): Promise<OnboardingStartResponse> {
    if (isMockModeEnabled()) {
      return {
        conversation_id: 'conv-mock-' + Date.now(),
        initial_message:
          "Welcome to CrowdSense! I'm your crowd comfort assistant. Let's customize your profile so you always know before you go.",
        current_question_id: 'overall_crowd_tolerance',
        current_question_text: 'How do you generally feel about being in busy crowds?',
        options: [
          { value: 'peaceful_only', label: 'I strictly avoid crowds and seek quiet, peaceful places' },
          { value: 'low_tolerance', label: 'I tolerate small groups but get stressed in dense crowds' },
          { value: 'moderate_tolerance', label: 'I feel comfortable in typical everyday busy environments' },
          { value: 'high_tolerance', label: 'I enjoy lively, bustling places like festivals or markets' },
        ],
        progress_percentage: 15,
      }
    }
    const response = await apiClient.post<OnboardingStartResponse>('/onboarding/start', data)
    return response.data
  },

  async chat(data: OnboardingChatRequest): Promise<OnboardingChatResponse> {
    if (isMockModeEnabled()) {
      return {
        conversation_id: data.conversation_id,
        assistant_reply:
          "Thank you for sharing that! Next, what is your comfort level with personal physical space in pedestrian areas?",
        next_question_id: 'personal_space_preference',
        next_question_text: 'How much personal space do you need when walking through public corridors?',
        options: [
          { value: 'needs_large_buffer', label: 'I need a wide 2m+ buffer and dislike being bumped into' },
          { value: 'comfortable_normal', label: 'Normal arm-length space is fine for me' },
          { value: 'tolerates_close', label: 'I am comfortable standing close in queues and corridors' },
        ],
        is_finished: false,
        progress_percentage: 45,
      }
    }
    const response = await apiClient.post<OnboardingChatResponse>('/onboarding/chat', data)
    return response.data
  },

  async getState(conversationId: string): Promise<Record<string, unknown>> {
    if (isMockModeEnabled()) {
      return {
        conversation_id: conversationId,
        is_finished: false,
        dialogue_history: [
          { role: 'assistant', text: 'Welcome to CrowdSense!' },
        ],
      }
    }
    const response = await apiClient.get<Record<string, unknown>>(`/onboarding/${conversationId}`)
    return response.data
  },

  async complete(conversationId: string): Promise<OnboardingCompleteResponse> {
    if (isMockModeEnabled()) {
      return {
        conversation_id: conversationId,
        user_id: 'mock-user-1234',
        status: 'completed',
        profile: MOCK_PROFILE,
      }
    }
    const response = await apiClient.post<OnboardingCompleteResponse>(
      `/onboarding/${conversationId}/complete`
    )
    return response.data
  },
}
