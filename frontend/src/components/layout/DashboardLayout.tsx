import React, { useState } from 'react'
import { Outlet, useNavigate, Link } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { MockModeBanner } from '../feedback/MockModeBanner'
import { useAuth } from '../../context/AuthContext'
import { Button } from '../ui/Button'
import { ErrorBoundary } from '../feedback/ErrorBoundary'
import { Menu, X, LogOut, User as UserIcon } from 'lucide-react'

export const DashboardLayout: React.FC = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
      <MockModeBanner />

      {/* Top Header */}
      <header className="h-16 border-b border-slate-200/80 bg-white sticky top-0 z-30 px-4 sm:px-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-lg text-slate-500 hover:bg-slate-100"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
          <Link to="/dashboard" className="flex items-center gap-2 md:hidden font-bold text-navy-950">
            Crowd<span className="text-brand-600">Sense</span>
          </Link>
          <div className="hidden md:block">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Personalized Crowd Intelligence Platform
            </span>
          </div>
        </div>

        {/* User Account Controls */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2.5 px-3 py-1.5 rounded-full bg-slate-100/80 border border-slate-200/60 text-xs">
            <div className="w-5 h-5 rounded-full bg-brand-600 text-white flex items-center justify-center font-bold text-[10px]">
              {user?.username?.charAt(0).toUpperCase() || user?.email?.charAt(0).toUpperCase() || 'U'}
            </div>
            <span className="font-medium text-slate-700 hidden sm:inline-block">
              {user?.username || user?.email}
            </span>
            <span className="text-[10px] uppercase font-semibold text-brand-700 bg-brand-50 px-1.5 py-0.5 rounded border border-brand-200">
              {user?.role || 'user'}
            </span>
          </div>

          <Button
            variant="ghost"
            size="sm"
            onClick={() => navigate('/profile')}
            className="hidden sm:inline-flex"
            leftIcon={<UserIcon className="w-4 h-4 text-slate-500" />}
          >
            Profile
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={handleLogout}
            leftIcon={<LogOut className="w-4 h-4 text-slate-500" />}
          >
            Log Out
          </Button>
        </div>
      </header>

      {/* Body Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Desktop Sidebar */}
        <div className="hidden md:flex">
          <Sidebar />
        </div>

        {/* Mobile Slide-over Sidebar */}
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-40 md:hidden flex">
            <div
              className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm"
              onClick={() => setMobileMenuOpen(false)}
            />
            <div className="relative z-50 w-64 bg-white shadow-xl flex flex-col">
              <Sidebar />
            </div>
          </div>
        )}

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-7xl mx-auto space-y-6">
            <ErrorBoundary>
              <Outlet />
            </ErrorBoundary>
          </div>
        </main>
      </div>
    </div>
  )
}
