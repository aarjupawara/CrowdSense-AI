import React, { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { destinationsApi } from '../../services/destinations.api'
import { forecastApi } from '../../services/forecast.api'
import { ForecastChart } from '../../components/charts/ForecastChart'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { Skeleton } from '../../components/ui/Skeleton'
import { EmptyState } from '../../components/feedback/EmptyState'
import {
  ArrowLeft,
  Sparkles,
  Radio,
  TrendingUp,
  MapPin,
  Calendar,
} from 'lucide-react'
import type { ForecastHorizon } from '../../types/forecast'

export const DestinationDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [selectedHorizon, setSelectedHorizon] = useState<ForecastHorizon>(1)

  // 1. Fetch all destinations to locate the matching corridor
  const { data: destinations = [], isLoading: isLoadingDestinations } = useQuery({
    queryKey: ['destinations-list'],
    queryFn: () => destinationsApi.list(),
  })

  const destination = destinations.find((d) => d.destination_id === id)

  // 2. Fetch footfall forecast for the selected horizon
  const {
    data: forecast,
    isLoading: isLoadingForecast,
    isError: isForecastError,
    refetch,
  } = useQuery({
    queryKey: ['forecast', destination?.name, selectedHorizon],
    queryFn: () =>
      forecastApi.predict({
        location_name: destination?.name || 'Grafton Street',
        target_timestamp: new Date().toISOString(),
        horizon_hours: selectedHorizon,
        recent_counts: [350.0, 420.0, 510.0, 580.0, 620.0],
        sensor_id: destination?.primary_sensor_id,
      }),
    enabled: !!destination?.name,
  })

  if (isLoadingDestinations) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-64 w-full rounded-2xl" />
      </div>
    )
  }

  if (!destination) {
    return (
      <EmptyState
        title="Destination not found"
        description="The requested Dublin pedestrian corridor could not be found."
        action={
          <Button variant="outline" size="sm" onClick={() => navigate('/explore')}>
            Return to Explorer
          </Button>
        }
      />
    )
  }

  const horizons: ForecastHorizon[] = [1, 3, 6, 12, 24]

  return (
    <div className="space-y-6">
      {/* Back button and page title */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div className="space-y-2">
          <button
            onClick={() => navigate('/explore')}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-brand-600 transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Back to Explorer</span>
          </button>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950">
              {destination.name}
            </h1>
            <Badge variant="primary" size="sm">
              {destination.corridor_type.replace(/_/g, ' ')}
            </Badge>
          </div>
          <p className="text-sm text-slate-500 max-w-2xl">{destination.description}</p>
        </div>

        <Button
          variant="primary"
          size="md"
          onClick={() =>
            navigate(`/comfort?destination=${encodeURIComponent(destination.name)}`)
          }
          leftIcon={<Sparkles className="w-4 h-4" />}
        >
          Check Personal Comfort
        </Button>
      </div>

      {/* Sensor Channel Details Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle flex items-start gap-3">
          <Radio className="w-5 h-5 text-brand-600 shrink-0 mt-0.5" />
          <div className="space-y-0.5">
            <p className="text-xs text-slate-500 font-medium">Primary Sensor</p>
            <p className="text-sm font-bold text-navy-950">{destination.primary_sensor_id}</p>
            <p className="text-[11px] text-slate-400">Overhead optical line counter</p>
          </div>
        </div>

        <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle flex items-start gap-3">
          <MapPin className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
          <div className="space-y-0.5">
            <p className="text-xs text-slate-500 font-medium">Geographic Coordinates</p>
            <p className="text-sm font-bold text-navy-950">
              {destination.latitude.toFixed(4)}, {destination.longitude.toFixed(4)}
            </p>
            <p className="text-[11px] text-slate-400">Dublin City Centre</p>
          </div>
        </div>

        <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle flex items-start gap-3">
          <Calendar className="w-5 h-5 text-purple-600 shrink-0 mt-0.5" />
          <div className="space-y-0.5">
            <p className="text-xs text-slate-500 font-medium">Data Baseline</p>
            <p className="text-sm font-bold text-navy-950">2023 – Dec 31, 2025</p>
            <p className="text-[11px] text-slate-400">Open sensor calibration records</p>
          </div>
        </div>
      </div>

      {/* Forecast Horizon Selector Tabs */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-brand-600" />
          <span className="text-sm font-bold text-navy-900">Forward Footfall Forecast Horizon:</span>
        </div>
        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-100/90 border border-slate-200/60">
          {horizons.map((h) => (
            <button
              key={h}
              onClick={() => setSelectedHorizon(h)}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                selectedHorizon === h
                  ? 'bg-white text-brand-700 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              +{h}h
            </button>
          ))}
        </div>
      </div>

      {/* Recharts Forecast Visualization */}
      {isLoadingForecast ? (
        <Skeleton className="h-80 w-full rounded-2xl" />
      ) : isForecastError || !forecast ? (
        <EmptyState
          title="Unable to generate forecast"
          description="The footfall forecasting engine could not produce predictions for this corridor."
          action={
            <Button variant="outline" size="sm" onClick={() => refetch()}>
              Retry Forecast
            </Button>
          }
        />
      ) : (
        <ForecastChart forecast={forecast} />
      )}
    </div>
  )
}
