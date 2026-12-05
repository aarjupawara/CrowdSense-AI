import type { PersonalComfortProfile } from './profile'

export interface OnboardingStartRequest {
  user_id?: string | null
  language_preference?: string
}

export interface OnboardingStartResponse {
  conversation_id: string
  initial_message: string
  current_question_id: string
  current_question_text: string
  options?: Array<{
    value: string
    label: string
    description?: string
  }>
  progress_percentage: number
}

export interface OnboardingChatRequest {
  conversation_id: string
  user_text: string
}

export interface OnboardingChatResponse {
  conversation_id: string
  assistant_reply: string
  next_question_id?: string | null
  next_question_text?: string | null
  options?: Array<{
    value: string
    label: string
    description?: string
  }>
  is_finished: boolean
  progress_percentage: number
  compiled_profile?: PersonalComfortProfile | null
}

export interface OnboardingCompleteResponse {
  conversation_id: string
  user_id: string
  status: string
  profile: PersonalComfortProfile
}
