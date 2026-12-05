import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { Button } from '../ui/Button'
import { ShieldCheck, Compass, LogIn } from 'lucide-react'

export const Navbar: React.FC = () => {
  const { isAuthenticated, user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-200/80 bg-white/80 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center text-white shadow-glow-primary group-hover:bg-brand-700 transition-colors">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <span className="text-xl font-bold tracking-tight text-navy-950 font-sans">
              Crowd<span className="text-brand-600">Sense</span>
            </span>
            <span className="hidden sm:inline-block ml-2 text-[10px] uppercase font-semibold text-brand-700 tracking-wider bg-brand-50 border border-brand-200 px-1.5 py-0.5 rounded">
              AI Comfort
            </span>
          </div>
        </Link>

        {/* Navigation Links */}
        <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
          <Link to="/explore" className="hover:text-brand-600 transition-colors flex items-center gap-1.5">
            <Compass className="w-4 h-4" />
            <span>Explore Destinations</span>
          </Link>
          <a href="#how-it-works" className="hover:text-brand-600 transition-colors">
            How It Works
          </a>
          <a href="#technology" className="hover:text-brand-600 transition-colors">
            AI Technology
          </a>
        </nav>

        {/* Auth CTA */}
        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <>
              <Button
                variant="outline"
                size="sm"
                onClick={() => navigate('/dashboard')}
              >
                Dashboard ({user?.username || 'Account'})
              </Button>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => logout()}
              >
                Log Out
              </Button>
            </>
          ) : (
            <>
              <Button
                variant="ghost"
                size="sm"
                leftIcon={<LogIn className="w-4 h-4" />}
                onClick={() => navigate('/login')}
              >
                Log In
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={() => navigate('/register')}
              >
                Get Started Free
              </Button>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
