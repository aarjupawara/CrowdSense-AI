import React from 'react'
import { Link } from 'react-router-dom'
import { ShieldCheck, Heart } from 'lucide-react'

const CURRENT_YEAR = 2026

export const Footer: React.FC = () => {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="md:col-span-2 space-y-3">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-lg bg-brand-600 flex items-center justify-center text-white">
                <ShieldCheck className="w-4 h-4" />
              </div>
              <span className="text-lg font-bold text-navy-950">
                Crowd<span className="text-brand-600">Sense</span>
              </span>
            </div>
            <p className="text-sm font-medium text-slate-700 italic">
              "Know before you go. Go where you feel comfortable."
            </p>
            <p className="text-xs text-slate-500 max-w-sm leading-relaxed">
              Personalized crowd comfort assistant powered by pedestrian footfall forecasting, computer vision, and transparent sensory alignment intelligence.
            </p>
          </div>

          <div>
            <h4 className="text-xs font-semibold text-slate-900 uppercase tracking-wider mb-3">Platform</h4>
            <ul className="space-y-2 text-sm text-slate-600">
              <li><Link to="/explore" className="hover:text-brand-600 transition-colors">Destination Explorer</Link></li>
              <li><Link to="/comfort" className="hover:text-brand-600 transition-colors">Comfort Assessment</Link></li>
              <li><Link to="/crowd-vision" className="hover:text-brand-600 transition-colors">Crowd Vision (Prototype)</Link></li>
              <li><Link to="/onboarding" className="hover:text-brand-600 transition-colors">Comfort Profiling</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-xs font-semibold text-slate-900 uppercase tracking-wider mb-3">Research & Transparency</h4>
            <p className="text-xs text-slate-500 leading-relaxed">
              Pedestrian footfall models trained on Dublin City Council open sensor observations (2023–2025). Image density analysis powered by CSRNet prototype architecture.
            </p>
            <p className="text-[11px] text-slate-400 mt-2">
              Heuristic comfort scores do not represent safety guarantees or real-time venue capacity caps.
            </p>
          </div>
        </div>

        <div className="border-t border-slate-100 mt-8 pt-6 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-400">
          <p>© {CURRENT_YEAR} CrowdSense AI. All rights reserved.</p>
          <p className="flex items-center gap-1 mt-2 sm:mt-0">
            Engineered with <Heart className="w-3.5 h-3.5 text-red-500 fill-current" /> for sensory comfort and neurodiversity.
          </p>
        </div>
      </div>
    </footer>
  )
}
