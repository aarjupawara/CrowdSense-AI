import { apiClient, isMockModeEnabled } from './client'
import { MOCK_COMFORT_ASSESSMENT } from './mockData'
import type {
  AssessmentRecordResponse,
  ComfortAssessmentRequest,
  ComfortAssessmentResponse,
} from '../types/comfort'

export const comfortApi = {
  async assess(data: ComfortAssessmentRequest): Promise<ComfortAssessmentResponse> {
    if (isMockModeEnabled()) {
      return {
        ...MOCK_COMFORT_ASSESSMENT,
        destination_name: data.destination_name,
        activity_type: data.activity_type,
        planned_time: data.planned_time,
      }
    }
    const response = await apiClient.post<ComfortAssessmentResponse>('/comfort/assess', data)
    return response.data
  },

  async getHistory(limit = 20, offset = 0): Promise<AssessmentRecordResponse[]> {
    if (isMockModeEnabled()) {
      return [
        {
          id: 'asmt-mock-01',
          user_id: 'mock-user-1234',
          destination_reference: 'Grafton Street',
          activity_type: 'shopping',
          planned_time: new Date().toISOString(),
          assessment_status: 'comfortable',
          preference_match_score: 82.5,
          reasons: ['Volume is comfortably below user threshold.'],
          factors_considered: ['hourly_footfall_volume', 'activity_type'],
          created_at: new Date(Date.now() - 3600000).toISOString(),
        },
      ]
    }
    const response = await apiClient.get<AssessmentRecordResponse[]>('/comfort/history', {
      params: { limit, offset },
    })
    return response.data
  },
}
