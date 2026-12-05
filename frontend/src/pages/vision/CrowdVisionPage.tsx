import React, { useState, useRef } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { visionApi } from '../../services/vision.api'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import {
  Camera,
  UploadCloud,
  AlertTriangle,
} from 'lucide-react'
import type { VisionEstimateResponse } from '../../types/vision'

export const CrowdVisionPage: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [generateHeatmap, setGenerateHeatmap] = useState(true)
  const [validationError, setValidationError] = useState<string | null>(null)
  const [visionResult, setVisionResult] = useState<VisionEstimateResponse | null>(null)

  const fileInputRef = useRef<HTMLInputElement>(null)

  // 1. Fetch Model Operational Status
  const { data: modelStatus } = useQuery({
    queryKey: ['vision-model-status'],
    queryFn: () => visionApi.getModelStatus(),
  })

  // 2. Vision analysis mutation
  const estimateMutation = useMutation({
    mutationFn: (file: File) => visionApi.estimate(file, generateHeatmap),
    onSuccess: (data) => {
      setVisionResult(data)
    },
    onError: (err: unknown) => {
      console.error('Vision analysis error:', err)
      setValidationError('Failed to analyze image. Please ensure file is valid.')
    },
  })

  const handleFileChange = (file: File) => {
    setValidationError(null)
    setVisionResult(null)

    // Validate size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      setValidationError('File size exceeds 10MB limit.')
      return
    }

    // Validate mime
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setValidationError('Invalid image format. Supported formats: JPEG, PNG, WebP.')
      return
    }

    setSelectedFile(file)
    const objectUrl = URL.createObjectURL(file)
    setPreviewUrl(objectUrl)
  }

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileChange(e.dataTransfer.files[0])
    }
  }

  return (
    <div className="space-y-8">
      {/* Page Header with Prototype Badge */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="prototype" size="md">
              <Camera className="w-3.5 h-3.5" />
              <span>Engine 2 — PROTOTYPE EVALUATION</span>
            </Badge>
            <Badge variant="neutral">Dilated CNN (CSRNet)</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950 mt-1">
            Crowd Vision Density Estimator
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Upload crowd photographs to estimate head counts and view localized density distribution heatmaps.
          </p>
        </div>
      </div>

      {/* Mandatory Prototype Transparency Notice */}
      <div className="p-4 rounded-xl bg-purple-50 border border-purple-200 text-xs text-purple-900 flex items-start gap-3 shadow-subtle">
        <AlertTriangle className="w-5 h-5 text-purple-600 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-bold text-purple-950 text-sm">
            PROTOTYPE EVALUATION ENGINE — RESEARCH NOTICE
          </p>
          <p className="text-purple-800 leading-relaxed">
            The CSRNet model is currently deployed with <strong>calibration-suite pilot weights</strong>. It is designed to demonstrate computer vision integration within CrowdSense. <strong>Never</strong> treat output estimates as certified venue safety occupancy caps, and <strong>never</strong> assume an uploaded photo reflects live current conditions at any destination.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left: Upload and Controls (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <Card className="border-slate-200 shadow-card">
            <CardHeader>
              <CardTitle className="text-lg">Upload Crowd Image</CardTitle>
              <CardDescription>
                Drag and drop a photo or click to browse (JPEG, PNG, WebP up to 10MB).
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Dropzone */}
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className="border-2 border-dashed border-slate-300 hover:border-brand-500 rounded-2xl p-6 text-center cursor-pointer transition-colors bg-slate-50/50 hover:bg-brand-50/30 flex flex-col items-center justify-center space-y-2"
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && handleFileChange(e.target.files[0])}
                />
                <div className="w-12 h-12 rounded-full bg-brand-50 text-brand-600 flex items-center justify-center">
                  <UploadCloud className="w-6 h-6" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-800">
                    Click to upload or drag & drop
                  </p>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Recommended: high-angle crowd corridors
                  </p>
                </div>
              </div>

              {validationError && (
                <p className="text-xs text-red-600 font-medium">{validationError}</p>
              )}

              {/* Heatmap Checkbox */}
              <label className="flex items-center gap-2.5 text-xs text-slate-700 cursor-pointer pt-1">
                <input
                  type="checkbox"
                  checked={generateHeatmap}
                  onChange={(e) => setGenerateHeatmap(e.target.checked)}
                  className="rounded border-slate-300 text-brand-600 focus:ring-brand-500 w-4 h-4"
                />
                <span className="font-medium">
                  Generate density heatmap visualization overlay
                </span>
              </label>

              {/* Action Button */}
              <Button
                variant="primary"
                size="md"
                className="w-full mt-2"
                disabled={!selectedFile || estimateMutation.isPending}
                isLoading={estimateMutation.isPending}
                onClick={() => selectedFile && estimateMutation.mutate(selectedFile)}
                leftIcon={<Camera className="w-4 h-4" />}
              >
                Analyze Crowd Density
              </Button>
            </CardContent>
          </Card>

          {/* Model Status Card */}
          <Card className="border-slate-200">
            <CardHeader className="pb-3">
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                Engine Architecture Specs
              </span>
              <CardTitle className="text-sm font-bold text-navy-900 mt-0.5">
                {modelStatus?.architecture || 'CSRNet Dilated Convolutional Backend'}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs text-slate-600">
              <div className="flex items-center justify-between">
                <span>Model State:</span>
                <span className="font-mono text-purple-700 font-bold uppercase">
                  {modelStatus?.status || 'PROTOTYPE'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span>Inference Device:</span>
                <span className="font-mono text-slate-800 uppercase">
                  {modelStatus?.device || 'CPU / TORCH'}
                </span>
              </div>
              <p className="text-[11px] text-slate-400 pt-2 border-t border-slate-100">
                {modelStatus?.limitations || 'Experimental prototype weights for verification.'}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Right: Preview and Vision Results (7 cols) */}
        <div className="lg:col-span-7 space-y-6">
          {previewUrl ? (
            <Card className="overflow-hidden border-slate-200 shadow-elevated">
              <CardHeader className="border-b border-slate-100 pb-3">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base font-bold text-navy-950">
                    Uploaded Image Inspection
                  </CardTitle>
                  <span className="text-xs text-slate-400">
                    {selectedFile?.name} ({(selectedFile?.size || 0) / 1024 < 1000 ? `${Math.round((selectedFile?.size || 0) / 1024)} KB` : `${((selectedFile?.size || 0) / (1024 * 1024)).toFixed(1)} MB`})
                  </span>
                </div>
              </CardHeader>
              <CardContent className="p-4 space-y-4">
                {/* Photo Container */}
                <div className="relative rounded-xl overflow-hidden bg-slate-900 max-h-80 flex items-center justify-center">
                  <img
                    src={previewUrl}
                    alt="Uploaded crowd"
                    className="max-h-80 w-auto object-contain mx-auto"
                  />
                  {visionResult?.heatmap_base64 && (
                    <img
                      src={`data:image/png;base64,${visionResult.heatmap_base64}`}
                      alt="Heatmap density overlay"
                      className="absolute inset-0 w-full h-full object-contain opacity-60 mix-blend-screen pointer-events-none"
                    />
                  )}
                </div>

                {/* Analysis Metric Cards */}
                {visionResult && (
                  <div className="space-y-4 pt-2">
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                        <span className="text-xs text-slate-500 font-medium">Estimated Head Count</span>
                        <p className="text-2xl font-bold text-navy-950 mt-1 flex items-baseline gap-1">
                          {visionResult.estimated_head_count}
                          <span className="text-xs text-slate-400 font-normal">individuals</span>
                        </p>
                      </div>

                      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                        <span className="text-xs text-slate-500 font-medium">Crowd Density Tier</span>
                        <p className="text-lg font-bold text-brand-600 capitalize mt-1.5">
                          {visionResult.density_level}
                        </p>
                      </div>

                      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
                        <span className="text-xs text-slate-500 font-medium">Inference Latency</span>
                        <p className="text-lg font-semibold text-slate-700 mt-1.5 font-mono">
                          {visionResult.inference_time_ms} ms
                        </p>
                      </div>
                    </div>

                    <div className="p-3.5 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900 space-y-1">
                      <p className="font-semibold">Analysis Limitations & Scope:</p>
                      <p className="text-amber-800 leading-relaxed">
                        {visionResult.limitations}
                      </p>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          ) : (
            <Card className="border-dashed h-96 flex items-center justify-center text-center p-8">
              <div className="max-w-sm space-y-2 text-slate-400">
                <Camera className="w-10 h-10 mx-auto text-slate-300" />
                <h3 className="font-semibold text-slate-700">No Image Uploaded</h3>
                <p className="text-xs text-slate-400">
                  Select or drag a crowd photo on the left to view the visual density distribution and estimated head count.
                </p>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
