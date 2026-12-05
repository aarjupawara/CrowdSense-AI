import { apiClient, isMockModeEnabled } from './client'
import { MOCK_FORECAST } from './mockData'
import type {
  ForecastModelStatusResponse,
  ForecastRequest,
  ForecastResponse,
} from '../types/forecast'
import type { DestinationResponse } from '../types/destination'

export const forecastApi = {
  async getLocations(): Promise<DestinationResponse[]> {
    if (isMockModeEnabled()) {
      return [
        {
          destination_id: 'grafton_street',
          name: 'Grafton Street',
          latitude: 53.3421,
          longitude: -6.2598,
          sensor_channels: ['grafton_st_north'],
          primary_sensor_id: 'dublin_cc_01',
          description: 'South City Centre pedestrian thoroughfare',
          corridor_type: 'retail_pedestrian',
        },
      ]
    }
    const response = await apiClient.get<DestinationResponse[]>('/forecast/locations')
    return response.data
  },

  async predict(data: ForecastRequest): Promise<ForecastResponse> {
    if (isMockModeEnabled()) {
      return {
        ...MOCK_FORECAST,
        location_name: data.location_name,
        horizon_hours: data.horizon_hours,
        requested_timestamp: data.target_timestamp,
      }
    }
    const response = await apiClient.post<ForecastResponse>('/forecast/predict', data)
    return response.data
  },

  async getModelStatus(): Promise<ForecastModelStatusResponse> {
    if (isMockModeEnabled()) {
      return {
        model_name: 'XGBoost Footfall Forecaster',
        model_version: '1.1.0-dublin-xgb-2025',
        artifact_path: 'artifacts/models/footfall/xgb_pipeline.pkl',
        status: 'operational',
        horizons_supported: [1, 3, 6, 12, 24],
      }
    }
    const response = await apiClient.get<ForecastModelStatusResponse>('/forecast/model-status')
    return response.data
  },
}
