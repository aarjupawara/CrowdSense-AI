import type { DestinationResponse } from '../types/destination'
import type { ForecastResponse } from '../types/forecast'
import type { ComfortAssessmentResponse } from '../types/comfort'
import type { PersonalComfortProfile } from '../types/profile'
import type { VisionEstimateResponse } from '../types/vision'

export const MOCK_DESTINATIONS: DestinationResponse[] = [
  {
    destination_id: 'grafton_street',
    name: 'Grafton Street',
    latitude: 53.3421,
    longitude: -6.2598,
    sensor_channels: ['grafton_st_north', 'grafton_st_south'],
    primary_sensor_id: 'dublin_cc_01',
    description: 'Premier pedestrian retail thoroughfare in Dublin south city centre.',
    corridor_type: 'retail_pedestrian',
  },
  {
    destination_id: 'henry_street',
    name: 'Henry Street / Coles Lane / Dunnes',
    latitude: 53.3498,
    longitude: -6.2625,
    sensor_channels: ['henry_st_east', 'henry_st_west'],
    primary_sensor_id: 'dublin_cc_02',
    description: 'Major high-volume retail corridor on Dublin north side.',
    corridor_type: 'retail_pedestrian',
  },
  {
    destination_id: 'temple_bar',
    name: 'Temple Bar Square',
    latitude: 53.3455,
    longitude: -6.2642,
    sensor_channels: ['temple_bar_entry'],
    primary_sensor_id: 'dublin_cc_03',
    description: 'Vibrant cultural, hospitality and nightlife quarter with dense foot traffic.',
    corridor_type: 'cultural_nightlife',
  },
  {
    destination_id: 'stephens_green',
    name: "St. Stephen's Green",
    latitude: 53.3382,
    longitude: -6.2591,
    sensor_channels: ['stephens_green_arch'],
    primary_sensor_id: 'dublin_cc_04',
    description: 'Historical public park offering quiet outdoor walking paths.',
    corridor_type: 'park_recreational',
  },
]

export const MOCK_FORECAST: ForecastResponse = {
  location_name: 'Grafton Street',
  sensor_channel_name: 'grafton_st_north',
  requested_timestamp: '2025-10-15T14:00:00Z',
  base_observation_timestamp: '2025-10-15T13:00:00Z',
  horizon_hours: 1,
  forecasted_pedestrians: 580.0,
  confidence_interval_low: 490.0,
  confidence_interval_high: 670.0,
  uncertainty_method: 'Residual quantile regression (80% CI)',
  measurement_unit: 'pedestrians/hour',
  model_name: 'XGBoost Footfall Forecaster',
  model_version: '1.1.0-dublin-xgb-2025',
  generated_at: new Date().toISOString(),
  source_period_start: '2023-01-01T00:00:00Z',
  source_period_end: '2025-12-31T23:00:00Z',
  latest_available_observation: '2025-12-31T23:00:00Z',
  data_freshness: 'Historical dataset concludes Dec 31, 2025. Not real-time live telemetry.',
  status: 'operational',
  limitations: 'Sensor captures directional corridor line-crossings, not continuous venue occupancy.',
}

export const MOCK_COMFORT_ASSESSMENT: ComfortAssessmentResponse = {
  destination_name: 'Grafton Street',
  activity_type: 'shopping',
  planned_time: '2026-11-25T15:00:00Z',
  preference_match_score: 82.5,
  assessment_status: 'comfortable',
  reasons: [
    'Forecasted pedestrian volume (580/hr) is within your moderate tolerance threshold.',
    'Outdoor pedestrian environment matches your preference.',
  ],
  factors_considered: ['hourly_footfall_volume', 'personal_density_threshold', 'activity_type'],
  unavailable_factors: ['realtime_acoustic_decibels', 'weather_precipitation'],
  crowd_metrics_used: {
    forecasted_pedestrians: 580.0,
    personal_threshold: 750.0,
  },
  models_evaluated: {
    footfall: '1.1.0-dublin-xgb-2025',
    comfort: '1.0.0-heuristic-match',
  },
  quieter_alternatives: [
    { time_slot: '10:00 - 11:00', estimated_crowd_score: 320, delta: '-45% lower footfall' },
    { time_slot: '19:00 - 20:00', estimated_crowd_score: 410, delta: '-29% lower footfall' },
  ],
  disclaimer:
    'Preference match score is a heuristic alignment index, not a certified occupancy probability.',
}

export const MOCK_PROFILE: PersonalComfortProfile = {
  user_id: 'mock-user-uuid-1234',
  profile_version: '1.0.0',
  overall_crowd_tolerance: 'moderate_tolerance',
  personal_space_preference: 'comfortable_normal',
  noise_tolerance: 'moderate_noise',
  queue_tolerance: 'short_queues_ok',
  preferred_environment: 'outdoor_preferred',
  preferred_visit_times: ['early_morning', 'evening'],
  activity_tolerances: {
    shopping: 'moderate_tolerance',
    dining: 'low_tolerance',
    sightseeing: 'high_tolerance',
  },
  preference_sources: {
    overall_crowd_tolerance: 'explicit_answer',
    personal_space_preference: 'explicit_answer',
  },
  unknown_fields: [],
  is_complete: true,
  summary_text:
    'Prefers moderate outdoor environments with normal personal space buffer. Enjoys mornings and evenings.',
}

export const MOCK_VISION_ESTIMATE: VisionEstimateResponse = {
  estimated_head_count: 34,
  density_level: 'moderate',
  density_per_m2: 0.85,
  heatmap_base64: null,
  model_name: 'CSRNet Dilated Convolutional Density Estimator',
  model_version: '0.1.0-prototype',
  evaluation_status: 'prototype',
  inference_time_ms: 124,
  limitations: 'PROTOTYPE: Trained on calibration pilot dataset. Not for safety-critical crowd management.',
  timestamp: new Date().toISOString(),
}
