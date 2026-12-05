import React from 'react'
import { NavLink } from 'react-router-dom'
import { cn } from '../../utils/cn'
import {
  LayoutDashboard,
  Compass,
  Sparkles,
  Camera,
  UserCheck,
  History,
  Settings,
  MessageSquare,
  ShieldCheck,
} from 'lucide-react'

export const Sidebar: React.FC = () => {
  const navItems = [
    { label: 'Dashboard', to: '/dashboard', icon: LayoutDashboard },
    { label: 'Comfort Assistant', to: '/onboarding', icon: MessageSquare },
    { label: 'Explore Destinations', to: '/explore', icon: Compass },
    { label: 'Comfort Assessment', to: '/comfort', icon: Sparkles },
    {
      label: 'Crowd Vision',
      to: '/crowd-vision',
      icon: Camera,
      badge: 'Prototype',
    },
    { label: 'My Comfort Profile', to: '/profile', icon: UserCheck },
    { label: 'History & Feedback', to: '/history', icon: History },
    { label: 'Settings', to: '/settings', icon: Settings },
  ]

  return (
    <aside className="w-64 border-r border-slate-200/80 bg-white flex flex-col shrink-0 min-h-[calc(100vh-4rem)]">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-100 flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-white shadow-sm">
          <ShieldCheck className="w-4 h-4" />
        </div>
        <div>
          <span className="text-base font-bold text-navy-950">
            Crowd<span className="text-brand-600">Sense</span>
          </span>
          <p className="text-[10px] text-slate-400 font-medium">Personal Comfort Portal</p>
        </div>
      </div>

      {/* Navigation List */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                cn(
                  'flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-brand-50 text-brand-700 font-semibold shadow-subtle'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                )
              }
            >
              <div className="flex items-center gap-3">
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </div>
              {item.badge && (
                <span className="text-[10px] uppercase font-semibold px-1.5 py-0.5 rounded bg-purple-50 text-purple-700 border border-purple-200">
                  {item.badge}
                </span>
              )}
            </NavLink>
          )
        })}
      </nav>

      {/* Sensor Data Footnote */}
      <div className="p-4 m-3 rounded-lg bg-slate-50 border border-slate-200/60 text-xs text-slate-500">
        <p className="font-semibold text-slate-700 mb-1">Dublin Sensor Coverage</p>
        <p className="text-[11px] leading-relaxed">
          Historical pedestrian footfall dataset (2023–2025). Models updated to December 31, 2025.
        </p>
      </div>
    </aside>
  )
}
