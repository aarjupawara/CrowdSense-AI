export interface ComfortAssessmentRequest {
  user_id?: string | null
  destination_name: string
  activity_type: string
  planned_time: string
  footfall_forecast?: number | null
  image_estimate?: number | null
}

export interface ComfortAssessmentResponse {
  destination_name: string
  activity_type: string
  planned_time: string
  preference_match_score: number
  assessment_status: 'comfortable' | 'acceptable' | 'crowded' | 'overwhelming' | 'insufficient_data'
  reasons: string[]
  factors_considered: string[]
  unavailable_factors: string[]
  crowd_metrics_used: Record<string, unknown>
  models_evaluated: Record<string, string>
  quieter_alternatives?: Array<{
    time_slot: string
    estimated_crowd_score: number
    delta: string
  }>
  disclaimer: string
}

export interface AssessmentRecordResponse {
  id: string
  user_id: string
  destination_reference: string
  activity_type: string
  planned_time?: string | null
  assessment_status: string
  preference_match_score: number
  reasons: string[]
  factors_considered: string[]
  created_at: string
}
