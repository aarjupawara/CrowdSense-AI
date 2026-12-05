import React, { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { profilesApi } from '../../services/profiles.api'
import { useAuth } from '../../context/AuthContext'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { Skeleton } from '../../components/ui/Skeleton'
import {
  Save,
  CheckCircle2,
  Sliders,
  Sparkles,
  Clock,
  Volume2,
  Maximize2,
} from 'lucide-react'
import type {
  CrowdTolerance,
  PersonalSpacePreference,
  NoiseTolerance,
  QueueTolerance,
  EnvironmentType,
  TimePreference,
} from '../../types/profile'

export const ProfileManagementPage: React.FC = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()

  // Form State
  const [crowdTolerance, setCrowdTolerance] = useState<CrowdTolerance>('moderate_tolerance')
  const [spacePreference, setSpacePreference] = useState<PersonalSpacePreference>('comfortable_normal')
  const [noiseTolerance, setNoiseTolerance] = useState<NoiseTolerance>('moderate_noise')
  const [queueTolerance, setQueueTolerance] = useState<QueueTolerance>('short_queues_ok')
  const [environment, setEnvironment] = useState<EnvironmentType>('outdoor_preferred')
  const [visitTimes, setVisitTimes] = useState<TimePreference[]>(['early_morning', 'evening'])

  const [saveSuccess, setSaveSuccess] = useState(false)

  // 1. Fetch user's profile
  const { data: profile, isLoading } = useQuery({
    queryKey: ['user-profile', user?.id],
    queryFn: () => profilesApi.getProfile(user?.id || ''),
    enabled: !!user?.id,
  })

  // 2. Fetch Natural Language Summary
  const { data: profileSummary } = useQuery({
    queryKey: ['profile-summary', user?.id],
    queryFn: () => profilesApi.getSummary(user?.id || ''),
    enabled: !!user?.id,
  })

  useEffect(() => {
    if (profile) {
      if (profile.overall_crowd_tolerance) setCrowdTolerance(profile.overall_crowd_tolerance)
      if (profile.personal_space_preference) setSpacePreference(profile.personal_space_preference)
      if (profile.noise_tolerance) setNoiseTolerance(profile.noise_tolerance)
      if (profile.queue_tolerance) setQueueTolerance(profile.queue_tolerance)
      if (profile.preferred_environment) setEnvironment(profile.preferred_environment)
      if (profile.preferred_visit_times) setVisitTimes(profile.preferred_visit_times)
    }
  }, [profile])

  // 3. Save Mutation
  const updateMutation = useMutation({
    mutationFn: () =>
      profilesApi.patchProfile(user?.id || '', {
        overall_crowd_tolerance: crowdTolerance,
        personal_space_preference: spacePreference,
        noise_tolerance: noiseTolerance,
        queue_tolerance: queueTolerance,
        preferred_environment: environment,
        preferred_visit_times: visitTimes,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['user-profile', user?.id] })
      queryClient.invalidateQueries({ queryKey: ['profile-summary', user?.id] })
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 3000)
    },
  })

  const toggleVisitTime = (t: TimePreference) => {
    if (visitTimes.includes(t)) {
      setVisitTimes(visitTimes.filter((item) => item !== t))
    } else {
      setVisitTimes([...visitTimes, t])
    }
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-64 w-full rounded-2xl" />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="primary">Sensory Profile Preferences</Badge>
            <Badge variant="success">Version {profile?.profile_version || '1.0.0'}</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950 mt-1">
            Personal Comfort Profile
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Manage your sensory comfort dimensions. Provenance is tracked transparently for explainable recommendations.
          </p>
        </div>

        <Button
          variant="primary"
          size="md"
          onClick={() => updateMutation.mutate()}
          isLoading={updateMutation.isPending}
          leftIcon={<Save className="w-4 h-4" />}
        >
          Save Preferences
        </Button>
      </div>

      {saveSuccess && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800 flex items-center gap-2 shadow-subtle">
          <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
          <span>
            <strong>Preferences Saved Successfully!</strong> Future comfort assessments will immediately reflect your updated tolerances.
          </span>
        </div>
      )}

      {/* Natural Language Executive Summary */}
      {profileSummary && (
        <div className="p-5 rounded-2xl bg-gradient-to-r from-brand-50/80 via-white to-sky-50/50 border border-brand-200/70 shadow-subtle space-y-2">
          <div className="flex items-center gap-2 text-xs font-bold text-brand-700 uppercase tracking-wider">
            <Sparkles className="w-4 h-4 text-brand-600" />
            <span>Executive Comfort Summary</span>
          </div>
          <p className="text-sm text-slate-700 leading-relaxed font-medium">
            "{profileSummary.summary}"
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* 1. Overall Crowd Density Tolerance */}
        <Card className="border-slate-200">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="text-base flex items-center gap-2">
                <Sliders className="w-4 h-4 text-brand-600" />
                <span>Overall Crowd Density Tolerance</span>
              </CardTitle>
              {profile?.preference_sources?.overall_crowd_tolerance && (
                <span className="text-[10px] text-slate-400 font-mono">
                  Source: {profile.preference_sources.overall_crowd_tolerance}
                </span>
              )}
            </div>
            <CardDescription className="text-xs">
              General comfort when navigating busy urban streets or commercial corridors.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {[
              { val: 'peaceful_only', title: 'Peaceful Only', desc: 'Strictly avoid crowds, seek quiet spaces' },
              { val: 'low_tolerance', title: 'Low Tolerance', desc: 'Light activity fine, dense crowds cause stress' },
              { val: 'moderate_tolerance', title: 'Moderate Tolerance', desc: 'Comfortable in everyday busy markets' },
              { val: 'high_tolerance', title: 'High Tolerance', desc: 'Enjoys bustling, vibrant environments' },
              { val: 'thrives_in_crowds', title: 'Thrives in Crowds', desc: 'Actively seeks dense, energetic gatherings' },
            ].map((opt) => (
              <label
                key={opt.val}
                className={`flex items-start gap-3 p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  crowdTolerance === opt.val
                    ? 'border-brand-500 bg-brand-50/60 font-semibold shadow-subtle text-brand-900'
                    : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="crowdTolerance"
                  value={opt.val}
                  checked={crowdTolerance === opt.val}
                  onChange={() => setCrowdTolerance(opt.val as CrowdTolerance)}
                  className="mt-0.5 text-brand-600 focus:ring-brand-500"
                />
                <div>
                  <p className="font-semibold text-slate-800">{opt.title}</p>
                  <p className="text-slate-500 text-[11px] font-normal">{opt.desc}</p>
                </div>
              </label>
            ))}
          </CardContent>
        </Card>

        {/* 2. Personal Physical Space Buffer */}
        <Card className="border-slate-200">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="text-base flex items-center gap-2">
                <Maximize2 className="w-4 h-4 text-emerald-600" />
                <span>Personal Physical Space Buffer</span>
              </CardTitle>
            </div>
            <CardDescription className="text-xs">
              Desired walking buffer distance in pedestrian walkways.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {[
              { val: 'needs_large_buffer', title: 'Needs Large Buffer (2m+)', desc: 'Distressed by close physical proximity' },
              { val: 'comfortable_normal', title: 'Comfortable Normal (1m)', desc: 'Standard arm-length personal walking distance' },
              { val: 'tolerates_close', title: 'Tolerates Close Contact', desc: 'Comfortable in tight corridors and queues' },
            ].map((opt) => (
              <label
                key={opt.val}
                className={`flex items-start gap-3 p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  spacePreference === opt.val
                    ? 'border-emerald-500 bg-emerald-50/60 font-semibold shadow-subtle text-emerald-900'
                    : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="spacePreference"
                  value={opt.val}
                  checked={spacePreference === opt.val}
                  onChange={() => setSpacePreference(opt.val as PersonalSpacePreference)}
                  className="mt-0.5 text-emerald-600 focus:ring-emerald-500"
                />
                <div>
                  <p className="font-semibold text-slate-800">{opt.title}</p>
                  <p className="text-slate-500 text-[11px] font-normal">{opt.desc}</p>
                </div>
              </label>
            ))}
          </CardContent>
        </Card>

        {/* 3. Noise & Sensory Tolerance */}
        <Card className="border-slate-200">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Volume2 className="w-4 h-4 text-purple-600" />
              <span>Acoustic & Noise Sensitivity</span>
            </CardTitle>
            <CardDescription className="text-xs">
              Preference regarding urban background noise and chatter volume.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {[
              { val: 'prefers_quiet', title: 'Prefers Quiet / Calm', desc: 'Overwhelmed by loud chatter and acoustic echo' },
              { val: 'moderate_noise', title: 'Moderate Background Hum', desc: 'Normal cafe or street noise is comfortable' },
              { val: 'enjoys_lively', title: 'Enjoys Lively & Energetic', desc: 'Thrives in loud, vibrant acoustic atmospheres' },
            ].map((opt) => (
              <label
                key={opt.val}
                className={`flex items-start gap-3 p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  noiseTolerance === opt.val
                    ? 'border-purple-500 bg-purple-50/60 font-semibold shadow-subtle text-purple-900'
                    : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-700'
                }`}
              >
                <input
                  type="radio"
                  name="noiseTolerance"
                  value={opt.val}
                  checked={noiseTolerance === opt.val}
                  onChange={() => setNoiseTolerance(opt.val as NoiseTolerance)}
                  className="mt-0.5 text-purple-600 focus:ring-purple-500"
                />
                <div>
                  <p className="font-semibold text-slate-800">{opt.title}</p>
                  <p className="text-slate-500 text-[11px] font-normal">{opt.desc}</p>
                </div>
              </label>
            ))}
          </CardContent>
        </Card>

        {/* 4. Preferred Visiting Times */}
        <Card className="border-slate-200">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <Clock className="w-4 h-4 text-sky-600" />
              <span>Preferred Visiting Windows</span>
            </CardTitle>
            <CardDescription className="text-xs">
              Select time intervals where you prefer to schedule outings.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-2">
              {[
                { val: 'early_morning', label: 'Early Morning (06:00 - 10:00)' },
                { val: 'midday', label: 'Midday (11:00 - 14:00)' },
                { val: 'afternoon', label: 'Afternoon (14:00 - 17:00)' },
                { val: 'evening', label: 'Evening (18:00 - 21:00)' },
                { val: 'late_night', label: 'Late Night (21:00+)' },
              ].map((time) => {
                const isSelected = visitTimes.includes(time.val as TimePreference)
                return (
                  <button
                    key={time.val}
                    type="button"
                    onClick={() => toggleVisitTime(time.val as TimePreference)}
                    className={`p-3 rounded-xl border text-xs text-left transition-all ${
                      isSelected
                        ? 'border-sky-500 bg-sky-50 text-sky-900 font-semibold shadow-subtle'
                        : 'border-slate-200 bg-white hover:bg-slate-50 text-slate-600'
                    }`}
                  >
                    {time.label}
                  </button>
                )
              })}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
