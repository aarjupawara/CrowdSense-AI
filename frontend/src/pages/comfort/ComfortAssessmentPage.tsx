import React, { useState, useEffect } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { destinationsApi } from '../../services/destinations.api'
import { comfortApi } from '../../services/comfort.api'
import { useAuth } from '../../context/AuthContext'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { ComfortGauge } from '../../components/charts/ComfortGauge'
import {
  Sparkles,
  Info,
  Clock,
  CheckCircle2,
  History,
} from 'lucide-react'
import type { ComfortAssessmentResponse } from '../../types/comfort'

export const ComfortAssessmentPage: React.FC = () => {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { user } = useAuth()

  const prefillDest = searchParams.get('destination') || ''

  const [destinationName, setDestinationName] = useState(prefillDest)
  const [activityType, setActivityType] = useState('shopping')
  const [plannedTime, setPlannedTime] = useState(() => {
    const d = new Date()
    d.setHours(d.getHours() + 2)
    return d.toISOString().slice(0, 16)
  })

  const [assessmentResult, setAssessmentResult] = useState<ComfortAssessmentResponse | null>(null)

  // 1. Fetch available corridors for the dropdown
  const { data: destinations = [] } = useQuery({
    queryKey: ['destinations-list'],
    queryFn: () => destinationsApi.list(),
  })

  useEffect(() => {
    if (prefillDest) {
      setDestinationName(prefillDest)
    } else if (destinations.length > 0) {
      setDestinationName((current) => current || destinations[0].name)
    }
  }, [prefillDest, destinations])

  // 2. Assessment mutation
  const assessMutation = useMutation({
    mutationFn: () =>
      comfortApi.assess({
        user_id: user?.id,
        destination_name: destinationName,
        activity_type: activityType,
        planned_time: new Date(plannedTime).toISOString(),
      }),
    onSuccess: (data) => {
      setAssessmentResult(data)
    },
  })

  const activities = [
    { value: 'shopping', label: 'Shopping / Retail' },
    { value: 'dining', label: 'Dining / Cafe' },
    { value: 'walking', label: 'Walking / Commute' },
    { value: 'sightseeing', label: 'Sightseeing / Tourism' },
  ]

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="primary">Heuristic Sensory Engine</Badge>
            <Badge variant="neutral">Transparent AI</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950 mt-1">
            Destination Comfort Assessment
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Evaluate whether predicted crowd conditions match your personal comfort tolerances before going out.
          </p>
        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={() => navigate('/history')}
          leftIcon={<History className="w-4 h-4 text-slate-500" />}
        >
          View Assessment History
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left Form (5 cols) */}
        <div className="lg:col-span-5 space-y-6">
          <Card className="shadow-card border-slate-200">
            <CardHeader>
              <CardTitle className="text-lg">Select Destination & Visit Time</CardTitle>
              <CardDescription>
                Customize your destination and planned schedule to generate an assessment.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Destination Dropdown */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
                  Verified Dublin Corridor
                </label>
                <select
                  value={destinationName}
                  onChange={(e) => setDestinationName(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-slate-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
                >
                  {destinations.map((d) => (
                    <option key={d.destination_id} value={d.name}>
                      {d.name} ({d.corridor_type.replace(/_/g, ' ')})
                    </option>
                  ))}
                </select>
              </div>

              {/* Activity Type Selection */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
                  Planned Activity Type
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {activities.map((act) => (
                    <button
                      key={act.value}
                      type="button"
                      onClick={() => setActivityType(act.value)}
                      className={`p-2.5 rounded-lg border text-xs font-medium text-left transition-all ${
                        activityType === act.value
                          ? 'border-brand-500 bg-brand-50 text-brand-700 font-semibold shadow-subtle'
                          : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
                      }`}
                    >
                      {act.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Planned Time Selector */}
              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
                  Planned Visit Timestamp
                </label>
                <input
                  type="datetime-local"
                  value={plannedTime}
                  onChange={(e) => setPlannedTime(e.target.value)}
                  className="w-full h-10 px-3 rounded-lg border border-slate-300 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
                />
              </div>

              <Button
                variant="primary"
                size="md"
                className="w-full mt-2"
                onClick={() => assessMutation.mutate()}
                isLoading={assessMutation.isPending}
                leftIcon={<Sparkles className="w-4 h-4" />}
              >
                Evaluate Comfort Score
              </Button>
            </CardContent>
          </Card>

          {/* Scientific Disclaimer Note */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 text-xs text-slate-500 space-y-1.5 leading-relaxed">
            <p className="font-semibold text-slate-700 flex items-center gap-1.5">
              <Info className="w-4 h-4 text-brand-600" />
              <span>Heuristic Index Disclaimer</span>
            </p>
            <p>
              The comfort score is a heuristic alignment metric between your stated sensory profile and projected footfall volume. It does not constitute a certified occupancy guarantee or safety declaration.
            </p>
          </div>
        </div>

        {/* Right Assessment Results (7 cols) */}
        <div className="lg:col-span-7">
          {!assessmentResult ? (
            <Card className="border-dashed h-96 flex items-center justify-center text-center p-8">
              <div className="max-w-sm space-y-2 text-slate-400">
                <Sparkles className="w-10 h-10 mx-auto text-slate-300" />
                <h3 className="font-semibold text-slate-700">No Assessment Generated Yet</h3>
                <p className="text-xs text-slate-400">
                  Select a Dublin destination corridor and planned visiting hour on the left, then click "Evaluate Comfort Score".
                </p>
              </div>
            </Card>
          ) : (
            <Card className="shadow-elevated border-slate-200/90 space-y-6">
              <CardHeader className="border-b border-slate-100 pb-4">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                  <div>
                    <CardTitle className="text-xl font-bold text-navy-950">
                      Assessment for {assessmentResult.destination_name}
                    </CardTitle>
                    <CardDescription>
                      Activity: <span className="capitalize font-medium text-slate-700">{assessmentResult.activity_type}</span> • Scheduled: {new Date(assessmentResult.planned_time).toLocaleString()}
                    </CardDescription>
                  </div>
                  <Badge variant={assessmentResult.assessment_status === 'comfortable' ? 'success' : 'warning'} size="md">
                    {assessmentResult.assessment_status.toUpperCase()}
                  </Badge>
                </div>
              </CardHeader>

              <CardContent className="space-y-6">
                {/* Score Gauge & Status */}
                <div className="flex flex-col sm:flex-row items-center justify-around p-6 rounded-2xl bg-gradient-to-b from-slate-50 to-white border border-slate-200/60 gap-6">
                  <ComfortGauge
                    score={assessmentResult.preference_match_score}
                    status={assessmentResult.assessment_status}
                    size="md"
                  />
                  <div className="space-y-2 max-w-xs text-center sm:text-left">
                    <h4 className="font-bold text-sm text-navy-900">Sensory Compatibility Verdict</h4>
                    <p className="text-xs text-slate-500 leading-relaxed">
                      {assessmentResult.assessment_status === 'comfortable'
                        ? 'This destination and time slot strongly aligns with your personal density threshold and space preferences.'
                        : 'Footfall volume is elevated. If you prefer low-stimulation spaces, review the recommended alternative times below.'}
                    </p>
                  </div>
                </div>

                {/* Explainable Reasons */}
                <div className="space-y-3">
                  <h4 className="text-xs font-semibold text-slate-800 uppercase tracking-wider">
                    Why this assessment was generated:
                  </h4>
                  <div className="space-y-2">
                    {assessmentResult.reasons.map((reason, i) => (
                      <div
                        key={i}
                        className="p-3 rounded-lg bg-emerald-50/60 border border-emerald-200/60 text-xs text-emerald-800 flex items-start gap-2.5"
                      >
                        <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                        <span>{reason}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Factors Evaluated vs Unavailable */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                  <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200/60 space-y-1.5">
                    <p className="font-semibold text-slate-700">Factors Considered:</p>
                    <ul className="list-disc pl-4 space-y-0.5 text-slate-600">
                      {assessmentResult.factors_considered.map((f, i) => (
                        <li key={i}>{f.replace(/_/g, ' ')}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200/60 space-y-1.5">
                    <p className="font-semibold text-slate-700">Currently Unavailable Factors:</p>
                    <ul className="list-disc pl-4 space-y-0.5 text-slate-400">
                      {assessmentResult.unavailable_factors.map((f, i) => (
                        <li key={i}>{f.replace(/_/g, ' ')}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Quieter Alternative Times */}
                {assessmentResult.quieter_alternatives &&
                  assessmentResult.quieter_alternatives.length > 0 && (
                    <div className="space-y-3 pt-2 border-t border-slate-100">
                      <div className="flex items-center gap-2">
                        <Clock className="w-4 h-4 text-brand-600" />
                        <h4 className="text-xs font-semibold text-slate-800 uppercase tracking-wider">
                          Recommended Quieter Visiting Windows
                        </h4>
                      </div>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        {assessmentResult.quieter_alternatives.map((alt, idx) => (
                          <div
                            key={idx}
                            className="p-3 rounded-xl border border-slate-200 bg-white hover:border-brand-300 transition-colors flex items-center justify-between text-xs"
                          >
                            <div>
                              <p className="font-bold text-navy-900">{alt.time_slot}</p>
                              <p className="text-slate-500 text-[11px] mt-0.5">
                                Est. Footfall: {alt.estimated_crowd_score}/hr
                              </p>
                            </div>
                            <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded">
                              {alt.delta}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
