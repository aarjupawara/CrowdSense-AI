export type CrowdTolerance =
  | 'peaceful_only'
  | 'low_tolerance'
  | 'moderate_tolerance'
  | 'high_tolerance'
  | 'thrives_in_crowds'
  | 'unknown'

export type PersonalSpacePreference =
  | 'needs_large_buffer'
  | 'comfortable_normal'
  | 'tolerates_close'
  | 'unknown'

export type NoiseTolerance =
  | 'prefers_quiet'
  | 'moderate_noise'
  | 'enjoys_lively'
  | 'unknown'

export type QueueTolerance =
  | 'avoids_queues'
  | 'short_queues_ok'
  | 'patient'
  | 'unknown'

export type EnvironmentType =
  | 'indoor_only'
  | 'outdoor_preferred'
  | 'any_environment'
  | 'unknown'

export type TimePreference =
  | 'early_morning'
  | 'midday'
  | 'afternoon'
  | 'evening'
  | 'late_night'
  | 'no_preference'

export interface PersonalComfortProfile {
  user_id: string
  profile_version: string
  created_at?: string
  updated_at?: string
  overall_crowd_tolerance: CrowdTolerance
  personal_space_preference: PersonalSpacePreference
  noise_tolerance: NoiseTolerance
  queue_tolerance: QueueTolerance
  preferred_environment: EnvironmentType
  preferred_visit_times: TimePreference[]
  activity_tolerances: Record<string, CrowdTolerance>
  optional_max_crowd_threshold?: number | null
  preference_sources: Record<string, string>
  unknown_fields: string[]
  is_complete: boolean
  summary_text?: string | null
}

export interface ProfilePatchRequest {
  overall_crowd_tolerance?: CrowdTolerance
  personal_space_preference?: PersonalSpacePreference
  noise_tolerance?: NoiseTolerance
  queue_tolerance?: QueueTolerance
  preferred_environment?: EnvironmentType
  preferred_visit_times?: TimePreference[]
  activity_tolerances?: Record<string, CrowdTolerance>
  optional_max_crowd_threshold?: number | null
}

export interface ProfileSummaryResponse {
  user_id: string
  is_complete: boolean
  summary: string
  core_traits: {
    crowd_tolerance: string
    noise_tolerance: string
    space_buffer: string
  }
}
