import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { ComfortGauge } from '../components/charts/ComfortGauge'

describe('ComfortGauge Component', () => {
  it('renders score value correctly', () => {
    render(<ComfortGauge score={85} status="comfortable" />)
    expect(screen.getByText('85')).toBeInTheDocument()
    expect(screen.getByText('Likely Comfortable')).toBeInTheDocument()
  })

  it('clamps scores above 100', () => {
    render(<ComfortGauge score={120} status="comfortable" />)
    expect(screen.getByText('100')).toBeInTheDocument()
  })

  it('displays crowded status badge', () => {
    render(<ComfortGauge score={35} status="crowded" />)
    expect(screen.getByText('35')).toBeInTheDocument()
    expect(screen.getByText('High Crowd Density')).toBeInTheDocument()
  })
})
