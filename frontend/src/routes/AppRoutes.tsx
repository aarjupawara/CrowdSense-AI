import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { PublicLayout } from '../components/layout/PublicLayout'
import { DashboardLayout } from '../components/layout/DashboardLayout'
import { ProtectedRoute } from './ProtectedRoute'
import { PublicOnlyRoute } from './PublicOnlyRoute'

// Pages
import { LandingPage } from '../pages/public/LandingPage'
import { LoginPage } from '../pages/public/LoginPage'
import { RegisterPage } from '../pages/public/RegisterPage'
import { ConversationalOnboardingPage } from '../pages/onboarding/ConversationalOnboardingPage'
import { PersonalizedDashboardPage } from '../pages/dashboard/PersonalizedDashboardPage'
import { DestinationExplorerPage } from '../pages/explore/DestinationExplorerPage'
import { DestinationDetailPage } from '../pages/explore/DestinationDetailPage'
import { ComfortAssessmentPage } from '../pages/comfort/ComfortAssessmentPage'
import { CrowdVisionPage } from '../pages/vision/CrowdVisionPage'
import { ProfileManagementPage } from '../pages/profile/ProfileManagementPage'
import { HistoryPage } from '../pages/history/HistoryPage'
import { SettingsPage } from '../pages/settings/SettingsPage'

export const AppRoutes: React.FC = () => {
  return (
    <Routes>
      {/* Public Pages */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<LandingPage />} />
        <Route
          path="/login"
          element={
            <PublicOnlyRoute>
              <LoginPage />
            </PublicOnlyRoute>
          }
        />
        <Route
          path="/register"
          element={
            <PublicOnlyRoute>
              <RegisterPage />
            </PublicOnlyRoute>
          }
        />
      </Route>

      {/* Protected Dashboard Pages */}
      <Route
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<PersonalizedDashboardPage />} />
        <Route path="/onboarding" element={<ConversationalOnboardingPage />} />
        <Route path="/explore" element={<DestinationExplorerPage />} />
        <Route path="/destinations/:id" element={<DestinationDetailPage />} />
        <Route path="/comfort" element={<ComfortAssessmentPage />} />
        <Route path="/crowd-vision" element={<CrowdVisionPage />} />
        <Route path="/profile" element={<ProfileManagementPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Route>

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
