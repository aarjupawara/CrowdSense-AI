import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { destinationsApi } from '../../services/destinations.api'
import { Input } from '../../components/ui/Input'
import { Button } from '../../components/ui/Button'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import { Skeleton } from '../../components/ui/Skeleton'
import { EmptyState } from '../../components/feedback/EmptyState'
import {
  Search,
  Bookmark,
  BookmarkCheck,
  TrendingUp,
  Sparkles,
  Info,
  Radio,
} from 'lucide-react'

export const DestinationExplorerPage: React.FC = () => {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchQuery, setSearchQuery] = useState('')

  // 1. Fetch destinations with optional query
  const {
    data: destinations = [],
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['destinations', searchQuery],
    queryFn: () =>
      searchQuery.trim()
        ? destinationsApi.search(searchQuery)
        : destinationsApi.list(),
  })

  // 2. Fetch user's saved bookmarks to show bookmark state
  const { data: savedList = [] } = useQuery({
    queryKey: ['saved-destinations'],
    queryFn: () => destinationsApi.listSaved(),
  })

  const savedNames = new Set(savedList.map((s) => s.destination_reference.toLowerCase()))

  // 3. Save destination mutation
  const saveMutation = useMutation({
    mutationFn: (name: string) =>
      destinationsApi.saveDestination({ destination_reference: name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['saved-destinations'] })
    },
  })

  return (
    <div className="space-y-6">
      {/* Page Title & Search Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="primary">Dublin Pedestrian Corridors</Badge>
            <Badge variant="neutral">Open Data 2023–2025</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950 mt-1">
            Destination & Sensor Explorer
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Discover verified pedestrian corridors with calibrated footfall sensors and forward forecasting.
          </p>
        </div>

        {/* Search Bar */}
        <div className="w-full md:w-80">
          <Input
            type="text"
            placeholder="Search by street or corridor..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            leftIcon={<Search className="w-4 h-4 text-slate-400" />}
          />
        </div>
      </div>

      {/* Sensor Notice Banner */}
      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 flex items-start gap-3 text-xs text-slate-600">
        <Info className="w-5 h-5 text-brand-600 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-semibold text-slate-800">
            Pedestrian Sensor Hardware & Temporal Coverage Notice
          </p>
          <p className="text-slate-500 leading-relaxed">
            Data streams correspond to Dublin City Council overhead optical pedestrian line-crossing counters. The verified calibration dataset concludes on <strong>December 31, 2025</strong>. It provides historical baseline and multi-horizon forward forecasts, not real-time telemetry or venue capacity caps.
          </p>
        </div>
      </div>

      {/* Destinations Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <Skeleton className="h-64 w-full rounded-2xl" />
          <Skeleton className="h-64 w-full rounded-2xl" />
          <Skeleton className="h-64 w-full rounded-2xl" />
        </div>
      ) : isError ? (
        <EmptyState
          title="Unable to load destinations"
          description="Failed to fetch verified corridors from backend. Ensure the FastAPI backend is running."
        />
      ) : destinations.length === 0 ? (
        <EmptyState
          title="No matching corridors found"
          description={`No verified Dublin sensor corridors matched "${searchQuery}".`}
          action={
            <Button variant="outline" size="sm" onClick={() => setSearchQuery('')}>
              Clear Search Filter
            </Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {destinations.map((dest) => {
            const isSaved = savedNames.has(dest.name.toLowerCase())

            return (
              <Card
                key={dest.destination_id}
                className="flex flex-col justify-between hover:shadow-elevated transition-all border-slate-200/90"
              >
                <CardHeader className="pb-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-bold text-brand-700 bg-brand-50 border border-brand-200/60 px-2 py-0.5 rounded-full uppercase tracking-wider">
                      {dest.corridor_type.replace(/_/g, ' ')}
                    </span>
                    <button
                      onClick={() => !isSaved && saveMutation.mutate(dest.name)}
                      disabled={isSaved || saveMutation.isPending}
                      className="text-slate-400 hover:text-brand-600 transition-colors p-1"
                      title={isSaved ? 'Bookmarked' : 'Bookmark Destination'}
                    >
                      {isSaved ? (
                        <BookmarkCheck className="w-5 h-5 text-emerald-600" />
                      ) : (
                        <Bookmark className="w-5 h-5" />
                      )}
                    </button>
                  </div>
                  <CardTitle className="text-lg mt-1 font-bold">{dest.name}</CardTitle>
                  <CardDescription className="line-clamp-2 text-xs leading-relaxed">
                    {dest.description}
                  </CardDescription>
                </CardHeader>

                <CardContent className="space-y-4 pt-0">
                  {/* Metadata Chips */}
                  <div className="space-y-1.5 text-xs text-slate-500 border-t border-slate-100 pt-3">
                    <div className="flex items-center justify-between">
                      <span className="flex items-center gap-1.5">
                        <Radio className="w-3.5 h-3.5 text-slate-400" />
                        <span>Primary Sensor:</span>
                      </span>
                      <span className="font-mono text-slate-700 font-medium">
                        {dest.primary_sensor_id}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Coordinates:</span>
                      <span className="font-mono text-slate-500 text-[11px]">
                        {dest.latitude.toFixed(4)}, {dest.longitude.toFixed(4)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Supported Horizons:</span>
                      <span className="text-slate-700 font-medium">1h, 3h, 6h, 12h, 24h</span>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="grid grid-cols-2 gap-2 pt-1">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => navigate(`/destinations/${dest.destination_id}`)}
                      leftIcon={<TrendingUp className="w-3.5 h-3.5" />}
                    >
                      View Forecast
                    </Button>
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() =>
                        navigate(`/comfort?destination=${encodeURIComponent(dest.name)}`)
                      }
                      leftIcon={<Sparkles className="w-3.5 h-3.5" />}
                    >
                      Check Comfort
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
