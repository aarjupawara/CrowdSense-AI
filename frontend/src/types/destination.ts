export interface DestinationResponse {
  destination_id: string
  name: string
  latitude: number
  longitude: number
  sensor_channels: string[]
  primary_sensor_id: string
  description: string
  corridor_type: string
}

export interface SavedDestinationResponse {
  id: string
  user_id: string
  destination_reference: string
  created_at: string
}

export interface SavedDestinationCreate {
  destination_reference: string
}
