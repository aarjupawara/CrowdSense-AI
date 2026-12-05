import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../../context/AuthContext'
import { profilesApi } from '../../services/profiles.api'
import { destinationsApi } from '../../services/destinations.api'
import { comfortApi } from '../../services/comfort.api'
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { Skeleton } from '../../components/ui/Skeleton'
import { EmptyState } from '../../components/feedback/EmptyState'
import {
  Sparkles,
  Compass,
  ArrowRight,
  TrendingUp,
  Bookmark,
  Plus,
  ChevronRight,
} from 'lucide-react'

export const PersonalizedDashboardPage: React.FC = () => {
  const { user } = useAuth()
  const navigate = useNavigate()

  // 1. Fetch User Comfort Profile
  const {
    data: profile,
    isLoading: isLoadingProfile,
  } = useQuery({
    queryKey: ['user-profile', user?.id],
    queryFn: () => profilesApi.getProfile(user?.id || ''),
    enabled: !!user?.id,
  })

  // 2. Fetch User Saved Destinations
  const {
    data: savedDestinations = [],
    isLoading: isLoadingSaved,
  } = useQuery({
    queryKey: ['saved-destinations'],
    queryFn: () => destinationsApi.listSaved(),
  })

  // 3. Fetch Recent Comfort Assessments History
  const {
    data: assessmentHistory = [],
    isLoading: isLoadingHistory,
  } = useQuery({
    queryKey: ['comfort-history'],
    queryFn: () => comfortApi.getHistory(5, 0),
  })

  // 4. Fetch Available Verified Destinations
  const {
    data: destinations = [],
    isLoading: isLoadingDestinations,
  } = useQuery({
    queryKey: ['destinations-list'],
    queryFn: () => destinationsApi.list(),
  })

  return (
    <div className="space-y-8">
      {/* 1. Welcome & Headline Section */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950 tracking-tight">
            Welcome back, {user?.username || 'Explorer'}
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            "Know before you go. Go where you feel comfortable."
          </p>
        </div>
        <div className="flex items-center gap-2.5">
          <Button
            variant="outline"
            size="sm"
            onClick={() => navigate('/explore')}
            leftIcon={<Compass className="w-4 h-4 text-slate-600" />}
          >
            Explore Corridors
          </Button>
          <Button
            variant="primary"
            size="sm"
            onClick={() => navigate('/comfort')}
            leftIcon={<Sparkles className="w-4 h-4" />}
          >
            Check Destination Comfort
          </Button>
        </div>
      </div>

      {/* 2. Top Metric Cards: Profile Status & Tolerances */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Profile Summary Card */}
        <Card className="border-brand-200/80 bg-gradient-to-br from-white to-brand-50/30">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-brand-700 uppercase tracking-wider">
                Personal Comfort Profile
              </span>
              <Badge variant={profile?.is_complete ? 'success' : 'warning'} size="sm">
                {profile?.is_complete ? 'Active & Configured' : 'Incomplete'}
              </Badge>
            </div>
            <CardTitle className="text-lg mt-1">
              {profile?.overall_crowd_tolerance?.replace(/_/g, ' ').toUpperCase() || 'MODERATE TOLERANCE'}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {isLoadingProfile ? (
              <div className="space-y-2">
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4" />
              </div>
            ) : (
              <>
                <p className="text-xs text-slate-600 leading-relaxed">
                  {profile?.summary_text ||
                    'You have set personalized tolerances for crowd density, personal space buffers, and noise levels.'}
                </p>
                <div className="pt-2 border-t border-brand-100 flex items-center justify-between text-xs">
                  <span className="text-slate-500">Space Buffer:</span>
                  <span className="font-semibold text-slate-800 capitalize">
                    {profile?.personal_space_preference?.replace(/_/g, ' ') || 'Comfortable Normal'}
                  </span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Noise Preference:</span>
                  <span className="font-semibold text-slate-800 capitalize">
                    {profile?.noise_tolerance?.replace(/_/g, ' ') || 'Moderate Noise'}
                  </span>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => navigate('/profile')}
                  className="w-full mt-2 text-brand-600 hover:text-brand-700 hover:bg-brand-50"
                  rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                >
                  Edit Sensory Tolerances
                </Button>
              </>
            )}
          </CardContent>
        </Card>

        {/* Footfall Forecasting Engine Overview */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Footfall Intelligence
              </span>
              <Badge variant="primary" size="sm">Dublin CC Sensors</Badge>
            </div>
            <CardTitle className="text-lg mt-1">Multi-Horizon Forecasting</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <p className="text-xs text-slate-500 leading-relaxed">
              XGBoost predictive engine supporting 1, 3, 6, 12, and 24-hour horizons across Dublin pedestrian retail corridors.
            </p>
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100 text-xs space-y-1">
              <div className="flex items-center justify-between font-semibold text-slate-700">
                <span>Model Version:</span>
                <span className="font-mono text-brand-700">1.1.0-xgb-2025</span>
              </div>
              <div className="flex items-center justify-between text-slate-500">
                <span>Dataset Period:</span>
                <span>2023–2025 Historical Baseline</span>
              </div>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate('/explore')}
              className="w-full"
              rightIcon={<TrendingUp className="w-3.5 h-3.5 text-slate-500" />}
            >
              View Forecast Corridors
            </Button>
          </CardContent>
        </Card>

        {/* Crowd Vision AI Card */}
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-purple-700 uppercase tracking-wider">
                Computer Vision
              </span>
              <Badge variant="prototype" size="sm">Prototype</Badge>
            </div>
            <CardTitle className="text-lg mt-1">Crowd Density Analysis</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <p className="text-xs text-slate-500 leading-relaxed">
              Upload a crowd photo to inspect head count estimations and density distribution heatmaps via CSRNet.
            </p>
            <div className="p-3 rounded-lg bg-purple-50/60 border border-purple-100 text-xs text-purple-900 space-y-0.5">
              <p className="font-semibold">Pilot Calibration Status</p>
              <p className="text-purple-700 text-[11px]">
                Operates on pilot weights. For research and comparative demonstrations only.
              </p>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => navigate('/crowd-vision')}
              className="w-full hover:border-purple-300"
              rightIcon={<ArrowRight className="w-3.5 h-3.5 text-purple-600" />}
            >
              Analyze Crowd Photo
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* 3. Main Split Section: Recent Comfort Assessments & Bookmarked Corridors */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left: Recent Assessments (2 cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold text-navy-950">Recent Comfort Assessments</h2>
              <p className="text-xs text-slate-500">
                Tailored evaluations generated against your sensory preferences.
              </p>
            </div>
            <Link
              to="/history"
              className="text-xs font-semibold text-brand-600 hover:text-brand-700 hover:underline flex items-center gap-1"
            >
              <span>View All History</span>
              <ChevronRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          {isLoadingHistory ? (
            <div className="space-y-3">
              <Skeleton className="h-20 w-full rounded-xl" />
              <Skeleton className="h-20 w-full rounded-xl" />
            </div>
          ) : assessmentHistory.length === 0 ? (
            <EmptyState
              title="No comfort assessments logged yet"
              description="Check any supported Dublin corridor to generate an explainable comfort match score."
              action={
                <Button
                  variant="primary"
                  size="sm"
                  onClick={() => navigate('/comfort')}
                  leftIcon={<Sparkles className="w-4 h-4" />}
                >
                  Run Your First Assessment
                </Button>
              }
            />
          ) : (
            <div className="space-y-3">
              {assessmentHistory.map((item) => (
                <Card key={item.id} className="hover:border-slate-300 transition-colors">
                  <CardContent className="p-4 flex items-center justify-between gap-4">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-sm text-navy-900">
                          {item.destination_reference}
                        </span>
                        <Badge
                          variant={
                            item.assessment_status === 'comfortable'
                              ? 'success'
                              : item.assessment_status === 'acceptable'
                              ? 'warning'
                              : 'danger'
                          }
                          size="sm"
                        >
                          {item.assessment_status}
                        </Badge>
                      </div>
                      <p className="text-xs text-slate-500">
                        Activity: <span className="capitalize font-medium text-slate-700">{item.activity_type}</span> • Match Score: <strong className="text-navy-950">{Math.round(item.preference_match_score)}/100</strong>
                      </p>
                      {item.reasons && item.reasons.length > 0 && (
                        <p className="text-xs text-slate-600 truncate max-w-md italic">
                          "{item.reasons[0]}"
                        </p>
                      )}
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => navigate(`/comfort?destination=${encodeURIComponent(item.destination_reference)}`)}
                      rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                    >
                      Re-assess
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* Right: Bookmarked Destinations (1 col) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold text-navy-950">Bookmarked Corridors</h2>
              <p className="text-xs text-slate-500">Quick shortcuts to your favorite places.</p>
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => navigate('/explore')}
              leftIcon={<Plus className="w-3.5 h-3.5" />}
              className="text-xs text-brand-600"
            >
              Add
            </Button>
          </div>

          {isLoadingSaved ? (
            <div className="space-y-2">
              <Skeleton className="h-14 w-full rounded-xl" />
              <Skeleton className="h-14 w-full rounded-xl" />
            </div>
          ) : savedDestinations.length === 0 ? (
            <Card className="border-dashed">
              <CardContent className="p-6 text-center text-xs text-slate-500 space-y-2">
                <Bookmark className="w-6 h-6 text-slate-300 mx-auto" />
                <p>No saved destinations yet.</p>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => navigate('/explore')}
                  className="mt-2"
                >
                  Browse Corridors
                </Button>
              </CardContent>
            </Card>
          ) : (
            <div className="space-y-2.5">
              {savedDestinations.map((saved) => (
                <div
                  key={saved.id}
                  className="p-3.5 rounded-xl bg-white border border-slate-200/80 shadow-subtle flex items-center justify-between hover:border-brand-300 transition-colors"
                >
                  <div className="space-y-0.5">
                    <p className="text-sm font-semibold text-navy-900">
                      {saved.destination_reference}
                    </p>
                    <p className="text-[11px] text-slate-400">
                      Saved on {new Date(saved.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() =>
                      navigate(`/comfort?destination=${encodeURIComponent(saved.destination_reference)}`)
                    }
                    className="text-brand-600 hover:text-brand-700 text-xs"
                  >
                    Assess
                  </Button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* 4. Supported Dublin Pedestrian Corridors Shortcuts */}
      <div className="space-y-4 pt-4 border-t border-slate-200/80">
        <div>
          <h2 className="text-lg font-bold text-navy-950">Verified Dublin Corridors</h2>
          <p className="text-xs text-slate-500">
            Select a verified pedestrian sensor location to inspect footfall models or comfort alignment.
          </p>
        </div>

        {isLoadingDestinations ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
            <Skeleton className="h-28 w-full rounded-xl" />
            <Skeleton className="h-28 w-full rounded-xl" />
            <Skeleton className="h-28 w-full rounded-xl" />
            <Skeleton className="h-28 w-full rounded-xl" />
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
            {destinations.slice(0, 4).map((dest) => (
              <Card key={dest.destination_id} className="hover:border-brand-400 transition-all">
                <CardContent className="p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] uppercase font-bold text-brand-600 bg-brand-50 px-2 py-0.5 rounded">
                      {dest.corridor_type.replace(/_/g, ' ')}
                    </span>
                    <span className="text-[10px] text-slate-400 font-mono">
                      {dest.primary_sensor_id}
                    </span>
                  </div>
                  <h4 className="font-bold text-sm text-navy-900 truncate">{dest.name}</h4>
                  <p className="text-xs text-slate-500 line-clamp-2 leading-relaxed">
                    {dest.description}
                  </p>
                  <Button
                    variant="outline"
                    size="sm"
                    className="w-full text-xs mt-2"
                    onClick={() => navigate(`/comfort?destination=${encodeURIComponent(dest.name)}`)}
                  >
                    Check Comfort
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
