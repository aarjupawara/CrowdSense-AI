import React from 'react'
import { cn } from '../../utils/cn'

interface ComfortGaugeProps {
  score: number // 0 to 100
  status: 'comfortable' | 'acceptable' | 'crowded' | 'overwhelming' | 'insufficient_data' | string
  size?: 'sm' | 'md' | 'lg'
}

export const ComfortGauge: React.FC<ComfortGaugeProps> = ({
  score,
  status,
  size = 'md',
}) => {
  const normalizedScore = Math.min(100, Math.max(0, Math.round(score)))

  const getStatusColor = () => {
    switch (status) {
      case 'comfortable':
        return {
          stroke: '#10B981',
          bg: 'bg-emerald-50',
          text: 'text-emerald-700',
          label: 'Likely Comfortable',
        }
      case 'acceptable':
        return {
          stroke: '#F59E0B',
          bg: 'bg-amber-50',
          text: 'text-amber-700',
          label: 'Acceptable Activity Level',
        }
      case 'crowded':
        return {
          stroke: '#F97316',
          bg: 'bg-orange-50',
          text: 'text-orange-700',
          label: 'High Crowd Density',
        }
      case 'overwhelming':
        return {
          stroke: '#EF4444',
          bg: 'bg-red-50',
          text: 'text-red-700',
          label: 'Dense / Potentially Overwhelming',
        }
      default:
        return {
          stroke: '#94A3B8',
          bg: 'bg-slate-50',
          text: 'text-slate-700',
          label: 'Insufficient Baseline Data',
        }
    }
  }

  const { stroke, bg, text, label } = getStatusColor()

  const radius = 40
  const circumference = 2 * Math.PI * radius
  const strokeDashoffset = circumference - (normalizedScore / 100) * circumference

  const dimensions = {
    sm: { w: 90, h: 90, strokeW: 7, text: 'text-xl', statusText: 'text-xs' },
    md: { w: 130, h: 130, strokeW: 10, text: 'text-3xl', statusText: 'text-sm' },
    lg: { w: 170, h: 170, strokeW: 12, text: 'text-4xl', statusText: 'text-base' },
  }

  const dim = dimensions[size]

  return (
    <div className="flex flex-col items-center text-center">
      <div className="relative inline-flex items-center justify-center">
        <svg width={dim.w} height={dim.h} className="transform -rotate-90">
          {/* Background circle */}
          <circle
            cx={dim.w / 2}
            cy={dim.h / 2}
            r={radius}
            fill="transparent"
            stroke="#E2E8F0"
            strokeWidth={dim.strokeW}
          />
          {/* Foreground progress circle */}
          <circle
            cx={dim.w / 2}
            cy={dim.h / 2}
            r={radius}
            fill="transparent"
            stroke={stroke}
            strokeWidth={dim.strokeW}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className="transition-all duration-700 ease-out"
          />
        </svg>

        {/* Center Score Value */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={cn('font-bold text-navy-950 font-sans tracking-tight', dim.text)}>
            {normalizedScore}
          </span>
          <span className="text-[10px] uppercase font-semibold text-slate-400">Match Index</span>
        </div>
      </div>

      {/* Label Badge */}
      <span
        className={cn(
          'mt-3 px-3 py-1 rounded-full font-semibold border border-transparent select-none',
          bg,
          text,
          dim.statusText
        )}
      >
        {label}
      </span>
    </div>
  )
}
