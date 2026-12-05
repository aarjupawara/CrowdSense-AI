export interface FeedbackSubmitRequest {
  user_id?: string | null
  destination_name: string
  visit_timestamp?: string | null
  expected_assessment_status?: string | null
  reported_experience: 'very_pleasant' | 'acceptable' | 'stressful' | 'overwhelming'
  free_text_comment?: string | null
  consent_for_model_tuning?: boolean
}

export interface FeedbackSubmitResponse {
  feedback_id: string
  status: string
  destination_name: string
  message: string
}
