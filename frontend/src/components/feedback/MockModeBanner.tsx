import React from 'react'
import { useMockMode } from '../../context/MockModeContext'
import { AlertCircle, ToggleRight, ToggleLeft } from 'lucide-react'

export const MockModeBanner: React.FC = () => {
  const { isMockMode, toggleMockMode } = useMockMode()

  if (!isMockMode) {
    return (
      <div className="bg-slate-900 text-slate-300 text-xs px-4 py-1.5 flex items-center justify-between border-b border-slate-800">
        <span className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span>Connected to FastAPI Backend API (Live Production Mode)</span>
        </span>
        <button
          onClick={toggleMockMode}
          className="flex items-center gap-1.5 hover:text-white transition-colors underline"
        >
          <ToggleLeft className="w-4 h-4 text-slate-400" />
          <span>Enable Dev Mock Mode</span>
        </button>
      </div>
    )
  }

  return (
    <div className="bg-amber-500 text-slate-950 font-medium text-xs px-4 py-2 flex items-center justify-between shadow-sm z-50">
      <div className="flex items-center gap-2">
        <AlertCircle className="w-4 h-4 shrink-0 text-slate-950" />
        <span>
          <strong>DEVELOPMENT MOCK MODE ACTIVE</strong>: Responses are simulated locally. Never used for certified production metrics.
        </span>
      </div>
      <button
        onClick={toggleMockMode}
        className="flex items-center gap-1.5 bg-slate-950 text-white px-2.5 py-1 rounded text-xs hover:bg-slate-800 transition-colors"
      >
        <ToggleRight className="w-4 h-4 text-amber-400" />
        <span>Switch to Live API</span>
      </button>
    </div>
  )
}
