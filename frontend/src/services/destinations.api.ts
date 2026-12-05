import { apiClient, isMockModeEnabled } from './client'
import { MOCK_DESTINATIONS } from './mockData'
import type {
  DestinationResponse,
  SavedDestinationCreate,
  SavedDestinationResponse,
} from '../types/destination'

export const destinationsApi = {
  async list(): Promise<DestinationResponse[]> {
    if (isMockModeEnabled()) {
      return MOCK_DESTINATIONS
    }
    const response = await apiClient.get<DestinationResponse[]>('/destinations')
    return response.data
  },

  async search(query: string): Promise<DestinationResponse[]> {
    if (isMockModeEnabled()) {
      const q = query.toLowerCase()
      return MOCK_DESTINATIONS.filter(
        (d) =>
          d.name.toLowerCase().includes(q) ||
          d.description.toLowerCase().includes(q)
      )
    }
    const response = await apiClient.get<DestinationResponse[]>('/destinations/search', {
      params: { q: query },
    })
    return response.data
  },

  async listSaved(): Promise<SavedDestinationResponse[]> {
    if (isMockModeEnabled()) {
      const saved = localStorage.getItem('crowdsense_saved_dests')
      if (saved) return JSON.parse(saved)
      return [
        {
          id: 'saved-001',
          user_id: 'mock-user-1234',
          destination_reference: 'Grafton Street',
          created_at: new Date().toISOString(),
        },
      ]
    }
    const response = await apiClient.get<SavedDestinationResponse[]>('/destinations/saved')
    return response.data
  },

  async saveDestination(data: SavedDestinationCreate): Promise<SavedDestinationResponse> {
    if (isMockModeEnabled()) {
      const saved = await this.listSaved()
      const newEntry: SavedDestinationResponse = {
        id: 'saved-' + Date.now(),
        user_id: 'mock-user-1234',
        destination_reference: data.destination_reference,
        created_at: new Date().toISOString(),
      }
      const updated = [...saved, newEntry]
      localStorage.setItem('crowdsense_saved_dests', JSON.stringify(updated))
      return newEntry
    }
    const response = await apiClient.post<SavedDestinationResponse>('/destinations/saved', data)
    return response.data
  },

  async removeSaved(savedId: string): Promise<void> {
    if (isMockModeEnabled()) {
      const saved = await this.listSaved()
      const updated = saved.filter((s) => s.id !== savedId)
      localStorage.setItem('crowdsense_saved_dests', JSON.stringify(updated))
      return
    }
    await apiClient.delete(`/destinations/saved/${savedId}`)
  },
}
