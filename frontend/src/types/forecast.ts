export type ForecastHorizon = 1 | 3 | 6 | 12 | 24

export interface ForecastRequest {
  location_name: string
  target_timestamp: string
  horizon_hours: ForecastHorizon
  recent_counts: number[]
  sensor_id?: string | null
}

export interface ForecastResponse {
  location_name: string
  sensor_channel_name: string
  requested_timestamp: string
  base_observation_timestamp: string
  horizon_hours: number
  forecasted_pedestrians: number
  confidence_interval_low: number
  confidence_interval_high: number
  uncertainty_method: string
  measurement_unit: string
  model_name: string
  model_version: string
  generated_at: string
  source_period_start: string
  source_period_end: string
  latest_available_observation: string
  data_freshness: string
  status: string
  limitations: string
}

export interface ForecastModelStatusResponse {
  model_name: string
  model_version: string
  artifact_path: string
  status: string
  horizons_supported: number[]
}
