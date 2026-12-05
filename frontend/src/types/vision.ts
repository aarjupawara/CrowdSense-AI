export interface VisionEstimateResponse {
  estimated_head_count: number
  density_level: 'sparse' | 'moderate' | 'dense' | 'congested'
  density_per_m2?: number | null
  heatmap_base64?: string | null
  model_name: string
  model_version: string
  evaluation_status: string // 'prototype'
  inference_time_ms: number
  limitations: string
  timestamp: string
}

export interface VisionModelStatusResponse {
  model_name: string
  architecture: string
  status: string // 'prototype'
  device: string
  weights_source: string
  limitations: string
}
