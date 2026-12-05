import { apiClient, isMockModeEnabled } from './client'
import type { FeedbackSubmitRequest, FeedbackSubmitResponse } from '../types/feedback'

export const feedbackApi = {
  async submit(data: FeedbackSubmitRequest): Promise<FeedbackSubmitResponse> {
    if (isMockModeEnabled()) {
      return {
        feedback_id: 'feed-mock-' + Date.now(),
        status: 'recorded',
        destination_name: data.destination_name,
        message: 'Thank you for your crowd feedback! Your insights help tune personalized predictions.',
      }
    }
    const response = await apiClient.post<FeedbackSubmitResponse>('/feedback/submit', data)
    return response.data
  },

  async getHistory(userId: string): Promise<Record<string, unknown>[]> {
    if (isMockModeEnabled()) {
      return [
        {
          id: 'feed-01',
          destination_name: 'Grafton Street',
          reported_experience: 'acceptable',
          free_text_comment: 'Busy near Stephen Green but manageable.',
          created_at: new Date(Date.now() - 86400000).toISOString(),
        },
      ]
    }
    const response = await apiClient.get<Record<string, unknown>[]>(`/feedback/history/${userId}`)
    return response.data
  },
}
