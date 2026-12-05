import React, { createContext, useContext, useEffect, useState } from 'react'
import { isMockModeEnabled, setMockMode } from '../services/client'

interface MockModeContextType {
  isMockMode: boolean
  toggleMockMode: () => void
}

const MockModeContext = createContext<MockModeContextType | undefined>(undefined)

export const MockModeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isMockMode, setIsMockModeState] = useState<boolean>(isMockModeEnabled())

  useEffect(() => {
    const handleUpdate = () => {
      setIsMockModeState(isMockModeEnabled())
    }
    window.addEventListener('mock_mode_changed', handleUpdate)
    return () => window.removeEventListener('mock_mode_changed', handleUpdate)
  }, [])

  const toggleMockMode = () => {
    const next = !isMockMode
    setMockMode(next)
    setIsMockModeState(next)
  }

  return (
    <MockModeContext.Provider value={{ isMockMode, toggleMockMode }}>
      {children}
    </MockModeContext.Provider>
  )
}

export const useMockMode = (): MockModeContextType => {
  const context = useContext(MockModeContext)
  if (!context) {
    throw new Error('useMockMode must be used within a MockModeProvider')
  }
  return context
}
