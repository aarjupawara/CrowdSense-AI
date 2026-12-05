import { apiClient, isMockModeEnabled } from './client'
import { MOCK_VISION_ESTIMATE } from './mockData'
import type { VisionEstimateResponse, VisionModelStatusResponse } from '../types/vision'

export const visionApi = {
  async estimate(file: File, generateHeatmap = true): Promise<VisionEstimateResponse> {
    if (isMockModeEnabled()) {
      return {
        ...MOCK_VISION_ESTIMATE,
        timestamp: new Date().toISOString(),
      }
    }
    const formData = new FormData()
    formData.append('file', file)
    formData.append('generate_heatmap', String(generateHeatmap))

    const response = await apiClient.post<VisionEstimateResponse>('/vision/estimate', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  async getModelStatus(): Promise<VisionModelStatusResponse> {
    if (isMockModeEnabled()) {
      return {
        model_name: 'CSRNet Dilated Convolutional Density Estimator',
        architecture: 'CSRNet (VGG16 frontend + dilated conv backend)',
        status: 'prototype',
        device: 'cpu',
        weights_source: 'calibration_pilot_weights.pth',
        limitations:
          'PROTOTYPE ONLY: Trained on calibration pilot dataset. Not for safety-critical crowd management.',
      }
    }
    const response = await apiClient.get<VisionModelStatusResponse>('/vision/model-status')
    return response.data
  },
}
