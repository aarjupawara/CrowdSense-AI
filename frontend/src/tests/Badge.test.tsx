import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Badge } from '../components/ui/Badge'

describe('Badge Component', () => {
  it('renders content', () => {
    render(<Badge>Verified</Badge>)
    expect(screen.getByText('Verified')).toBeInTheDocument()
  })

  it('renders prototype badge styling', () => {
    const { container } = render(<Badge variant="prototype">Prototype</Badge>)
    expect(container.firstChild).toHaveClass('bg-purple-50')
    expect(container.firstChild).toHaveClass('text-purple-700')
  })
})
