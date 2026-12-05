import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../../components/ui/Button'
import { Card, CardContent } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import {
  ShieldCheck,
  TrendingUp,
  Camera,
  Heart,
  Sparkles,
  ArrowRight,
  Clock,
  Compass,
} from 'lucide-react'

export const LandingPage: React.FC = () => {
  const navigate = useNavigate()

  return (
    <div className="space-y-24 pb-20">
      {/* 1. Hero Section */}
      <section className="relative overflow-hidden pt-12 pb-20 lg:pt-20 lg:pb-28">
        {/* Subtle background glow */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-7xl h-96 bg-gradient-to-b from-brand-100/50 to-transparent blur-3xl -z-10 pointer-events-none" />

        <div className="max-w-5xl mx-auto px-4 sm:px-6 text-center space-y-6">
          <Badge variant="primary" size="md" className="mx-auto shadow-sm">
            <Sparkles className="w-3.5 h-3.5 text-brand-600" />
            <span>AI-Powered Personalized Crowd Intelligence</span>
          </Badge>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-navy-950 tracking-tight leading-[1.15]">
            Find Your Comfortable Place <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-600 via-brand-500 to-sky-600">
              in Every Crowd.
            </span>
          </h1>

          <p className="text-lg sm:text-xl text-slate-600 max-w-3xl mx-auto leading-relaxed">
            Different people experience crowds differently. CrowdSense combines predictive footfall models, computer vision, and your personal sensory preferences so you can make informed destination choices.
          </p>

          <p className="text-sm font-semibold text-brand-700 italic tracking-wide">
            "Know before you go. Go where you feel comfortable."
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Button
              variant="primary"
              size="lg"
              rightIcon={<ArrowRight className="w-4 h-4" />}
              onClick={() => navigate('/register')}
              className="w-full sm:w-auto shadow-lg shadow-brand-500/25"
            >
              Discover Your Crowd Comfort
            </Button>
            <Button
              variant="outline"
              size="lg"
              onClick={() => {
                document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' })
              }}
              className="w-full sm:w-auto"
            >
              Explore How It Works
            </Button>
          </div>

          {/* Quick Metrics Bar */}
          <div className="pt-12 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto text-left">
            <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle">
              <div className="flex items-center gap-2 text-brand-600 font-semibold text-xs uppercase tracking-wider mb-1">
                <Clock className="w-4 h-4" />
                <span>Forecasting</span>
              </div>
              <p className="text-xl font-bold text-navy-950">1h to 24h</p>
              <p className="text-xs text-slate-500 mt-0.5">XGBoost Horizon Models</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle">
              <div className="flex items-center gap-2 text-emerald-600 font-semibold text-xs uppercase tracking-wider mb-1">
                <Heart className="w-4 h-4" />
                <span>Personalized</span>
              </div>
              <p className="text-xl font-bold text-navy-950">5 Dimensions</p>
              <p className="text-xs text-slate-500 mt-0.5">Sensory & Space Tolerances</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle">
              <div className="flex items-center gap-2 text-purple-600 font-semibold text-xs uppercase tracking-wider mb-1">
                <Camera className="w-4 h-4" />
                <span>Vision AI</span>
              </div>
              <p className="text-xl font-bold text-navy-950">CSRNet Model</p>
              <p className="text-xs text-slate-500 mt-0.5">Head Count & Density Map</p>
            </div>
            <div className="p-4 rounded-xl bg-white border border-slate-200/80 shadow-subtle">
              <div className="flex items-center gap-2 text-sky-600 font-semibold text-xs uppercase tracking-wider mb-1">
                <ShieldCheck className="w-4 h-4" />
                <span>Transparency</span>
              </div>
              <p className="text-xl font-bold text-navy-950">Zero Guesswork</p>
              <p className="text-xs text-slate-500 mt-0.5">Clear Factor Breakdowns</p>
            </div>
          </div>
        </div>
      </section>

      {/* 2. Section: How CrowdSense Works */}
      <section id="how-it-works" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <Badge variant="primary">Workflow</Badge>
          <h2 className="text-3xl font-bold text-navy-950 tracking-tight">How CrowdSense Works</h2>
          <p className="text-slate-600 text-sm">
            Four transparent steps from conversational onboarding to personalized comfort recommendations.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card className="relative hover:shadow-elevated transition-shadow">
            <CardContent className="pt-6 space-y-3">
              <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-bold text-base border border-brand-200">
                1
              </div>
              <h3 className="font-semibold text-navy-900 text-base">Conversational Profile</h3>
              <p className="text-xs text-slate-500 leading-relaxed">
                Chat with our comfort assistant to specify your personal crowd density threshold, noise preference, space buffer, and time-of-day tolerances.
              </p>
            </CardContent>
          </Card>

          <Card className="relative hover:shadow-elevated transition-shadow">
            <CardContent className="pt-6 space-y-3">
              <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-bold text-base border border-brand-200">
                2
              </div>
              <h3 className="font-semibold text-navy-900 text-base">Footfall Forecasting</h3>
              <p className="text-xs text-slate-500 leading-relaxed">
                Engine 1 (XGBoost) calculates forward pedestrian line-crossings with residual quantile uncertainty bands across 1h, 3h, 6h, 12h, and 24h horizons.
              </p>
            </CardContent>
          </Card>

          <Card className="relative hover:shadow-elevated transition-shadow">
            <CardContent className="pt-6 space-y-3">
              <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-bold text-base border border-brand-200">
                3
              </div>
              <h3 className="font-semibold text-navy-900 text-base">Sensory Alignment</h3>
              <p className="text-xs text-slate-500 leading-relaxed">
                Our rule-based comfort engine matches forecasted conditions with your profile, producing a 0–100 heuristic match score and explainable reasons.
              </p>
            </CardContent>
          </Card>

          <Card className="relative hover:shadow-elevated transition-shadow">
            <CardContent className="pt-6 space-y-3">
              <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 flex items-center justify-center font-bold text-base border border-brand-200">
                4
              </div>
              <h3 className="font-semibold text-navy-900 text-base">Quieter Visiting Times</h3>
              <p className="text-xs text-slate-500 leading-relaxed">
                If your chosen destination or hour is likely crowded, CrowdSense highlights alternative visiting slots with lower projected footfall.
              </p>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* 3. Section: Personalized Crowd Comfort */}
      <section className="bg-gradient-to-b from-white to-slate-100/60 border-y border-slate-200/80 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          <div className="space-y-6">
            <Badge variant="success">Neuroinclusive Comfort</Badge>
            <h2 className="text-3xl font-bold text-navy-950 tracking-tight leading-snug">
              Every Individual Has a Unique Crowd Comfort Threshold.
            </h2>
            <p className="text-slate-600 text-sm leading-relaxed">
              Traditional map apps only show generic "busier than usual" bars. They don't know whether you are neurodivergent, require physical mobility space, prefer peaceful calm, or thrive in vibrant gatherings.
            </p>
            <div className="space-y-3">
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mt-0.5 shrink-0">
                  <ShieldCheck className="w-3.5 h-3.5" />
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-navy-900">Personal Space Buffers</h4>
                  <p className="text-xs text-slate-500">Customize whether you need a wide 2-meter buffer or are comfortable in normal queues.</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mt-0.5 shrink-0">
                  <ShieldCheck className="w-3.5 h-3.5" />
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-navy-900">Acoustic & Noise Sensitivity</h4>
                  <p className="text-xs text-slate-500">Filter places by sensory load and acoustic tranquility preferences.</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <div className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mt-0.5 shrink-0">
                  <ShieldCheck className="w-3.5 h-3.5" />
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-navy-900">Activity-Specific Tolerances</h4>
                  <p className="text-xs text-slate-500">Tolerate bustling outdoor concerts, but prefer quiet, peaceful cafes for work.</p>
                </div>
              </div>
            </div>
            <Button
              variant="primary"
              size="md"
              onClick={() => navigate('/onboarding')}
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              Set Up Your Comfort Profile
            </Button>
          </div>

          <div className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-elevated space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Sample Profile Assessment</span>
              <Badge variant="success">Comfortable (88/100)</Badge>
            </div>
            <div className="space-y-2">
              <h4 className="text-base font-bold text-navy-900">Grafton Street for Shopping</h4>
              <p className="text-xs text-slate-500">Planned for Tomorrow at 10:30 AM</p>
            </div>
            <div className="p-3.5 rounded-lg bg-emerald-50/70 border border-emerald-200/60 text-xs text-emerald-800 space-y-1">
              <p className="font-semibold">Why this destination matches your preferences:</p>
              <ul className="list-disc pl-4 space-y-0.5 text-emerald-700">
                <li>Forecasted volume (340/hr) is well within your 600/hr threshold.</li>
                <li>Outdoor corridor matches your environment preference.</li>
                <li>10:30 AM falls into your preferred morning visiting window.</li>
              </ul>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-100 text-xs text-slate-500">
              <span className="font-semibold text-slate-700">Factors Considered:</span> Pedestrian line-crossings, shopping activity profile, morning time window.
            </div>
          </div>
        </div>
      </section>

      {/* 4. Section: AI Technology (Footfall & Vision) */}
      <section id="technology" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <Badge variant="primary">Engines</Badge>
          <h2 className="text-3xl font-bold text-navy-950 tracking-tight">Two AI/ML Engines Built for Accuracy</h2>
          <p className="text-slate-600 text-sm">
            Combining statistical time-series forecasting with deep learning computer vision.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Engine 1 */}
          <Card className="hover:border-brand-300 transition-colors">
            <CardContent className="pt-6 space-y-4">
              <div className="flex items-center justify-between">
                <Badge variant="primary">Engine 1 — Operational</Badge>
                <TrendingUp className="w-5 h-5 text-brand-600" />
              </div>
              <h3 className="text-xl font-bold text-navy-900">Footfall Forecasting (XGBoost)</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Trained on over 1,050,000 processed hourly records from Dublin City Council pedestrian sensors covering 2023–2025. Predicts line-crossings with residual quantile regression for realistic upper and lower bounds.
              </p>
              <div className="space-y-1.5 text-xs text-slate-500 border-t border-slate-100 pt-3">
                <p><strong>Supported Horizons:</strong> 1h, 3h, 6h, 12h, 24h forward</p>
                <p><strong>Data Coverage:</strong> Concludes December 31, 2025 (Historical dataset)</p>
                <p><strong>Metric:</strong> Directional Pedestrians per Hour</p>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={() => navigate('/explore')}
                className="w-full mt-2"
              >
                Inspect Corridors & Forecasts
              </Button>
            </CardContent>
          </Card>

          {/* Engine 2 */}
          <Card className="hover:border-purple-300 transition-colors">
            <CardContent className="pt-6 space-y-4">
              <div className="flex items-center justify-between">
                <Badge variant="prototype">Engine 2 — Prototype</Badge>
                <Camera className="w-5 h-5 text-purple-600" />
              </div>
              <h3 className="text-xl font-bold text-navy-900">Crowd Vision (CSRNet)</h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Deep convolutional neural network employing dilated convolutions to estimate head count and generate density distribution heatmaps from uploaded crowd photos.
              </p>
              <div className="space-y-1.5 text-xs text-slate-500 border-t border-slate-100 pt-3">
                <p><strong>Status:</strong> Prototype evaluation with calibration weights</p>
                <p><strong>Outputs:</strong> Head count estimate, density level, optional heatmap</p>
                <p><strong>Disclaimer:</strong> Not certified for safety-critical capacity caps</p>
              </div>
              <Button
                variant="outline"
                size="sm"
                onClick={() => navigate('/crowd-vision')}
                className="w-full mt-2"
              >
                Try Crowd Vision Upload
              </Button>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* 5. Section: Why CrowdSense is Different */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <Badge variant="neutral">Comparison</Badge>
          <h2 className="text-3xl font-bold text-navy-950 tracking-tight">Why CrowdSense is Different</h2>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-400 font-semibold uppercase tracking-wider">
                <th className="py-3 px-4">Feature Dimension</th>
                <th className="py-3 px-4 text-slate-500">Generic Map Apps</th>
                <th className="py-3 px-4 text-brand-600 font-bold bg-brand-50/50 rounded-t-lg">CrowdSense Platform</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              <tr>
                <td className="py-3.5 px-4 font-semibold text-navy-900">Personal Sensory Profiling</td>
                <td className="py-3.5 px-4 text-slate-400">None (one-size-fits-all)</td>
                <td className="py-3.5 px-4 font-medium text-brand-700 bg-brand-50/30">Customized 5-dimension sensory preferences</td>
              </tr>
              <tr>
                <td className="py-3.5 px-4 font-semibold text-navy-900">Explainable Decisions</td>
                <td className="py-3.5 px-4 text-slate-400">Opaque pink bar charts</td>
                <td className="py-3.5 px-4 font-medium text-brand-700 bg-brand-50/30">Explicit list of reasons and factors considered</td>
              </tr>
              <tr>
                <td className="py-3.5 px-4 font-semibold text-navy-900">Forward Forecasting</td>
                <td className="py-3.5 px-4 text-slate-400">Heuristic averages</td>
                <td className="py-3.5 px-4 font-medium text-brand-700 bg-brand-50/30">XGBoost models with uncertainty intervals</td>
              </tr>
              <tr>
                <td className="py-3.5 px-4 font-semibold text-navy-900">Crowd Vision Photo Analysis</td>
                <td className="py-3.5 px-4 text-slate-400">None</td>
                <td className="py-3.5 px-4 font-medium text-brand-700 bg-brand-50/30">CSRNet density map & head count estimation</td>
              </tr>
              <tr>
                <td className="py-3.5 px-4 font-semibold text-navy-900">Quieter Alternative Hours</td>
                <td className="py-3.5 px-4 text-slate-400">Manual scrolling</td>
                <td className="py-3.5 px-4 font-medium text-brand-700 bg-brand-50/30">Automated ranked alternative visiting windows</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      {/* 6. Final Call to Action */}
      <section className="max-w-5xl mx-auto px-4 sm:px-6">
        <div className="rounded-3xl bg-gradient-to-r from-brand-600 via-brand-700 to-navy-950 p-8 sm:p-12 text-center text-white space-y-6 shadow-2xl relative overflow-hidden">
          <div className="absolute top-0 right-0 -mr-16 -mt-16 w-64 h-64 bg-white/10 rounded-full blur-2xl pointer-events-none" />
          <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
            Ready to Take Control of Your Crowd Comfort?
          </h2>
          <p className="text-brand-100 text-sm sm:text-base max-w-2xl mx-auto">
            Create your account today. Build your personalized comfort profile in minutes and explore Dublin pedestrian corridors with confidence.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-2">
            <Button
              variant="secondary"
              size="lg"
              onClick={() => navigate('/register')}
              className="bg-white text-navy-950 hover:bg-slate-100 shadow-md font-semibold"
            >
              Create Free Account
            </Button>
            <Button
              variant="outline"
              size="lg"
              onClick={() => navigate('/explore')}
              className="border-white/30 text-white hover:bg-white/10"
              leftIcon={<Compass className="w-4 h-4" />}
            >
              Browse Dublin Corridors
            </Button>
          </div>
        </div>
      </section>
    </div>
  )
}
