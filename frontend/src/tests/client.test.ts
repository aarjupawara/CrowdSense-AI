import { describe, it, expect, beforeEach } from 'vitest'
import { isMockModeEnabled, setMockMode } from '../services/client'

describe('API Client & Mock Mode Controls', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('defaults to false when environment variable is unset', () => {
    expect(isMockModeEnabled()).toBe(false)
  })

  it('can toggle mock mode on and off', () => {
    setMockMode(true)
    expect(isMockModeEnabled()).toBe(true)

    setMockMode(false)
    expect(isMockModeEnabled()).toBe(false)
  })
})
