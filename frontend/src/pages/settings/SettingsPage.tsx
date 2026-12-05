import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useMockMode } from '../../context/MockModeContext'
import { authApi } from '../../services/auth.api'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'
import { Modal } from '../../components/ui/Modal'
import { Badge } from '../../components/ui/Badge'
import {
  Settings,
  User,
  ShieldAlert,
  Save,
  CheckCircle2,
  Trash2,
  ToggleRight,
  ToggleLeft,
  AlertTriangle,
} from 'lucide-react'

export const SettingsPage: React.FC = () => {
  const { user, updateProfile, logout } = useAuth()
  const { isMockMode, toggleMockMode } = useMockMode()
  const navigate = useNavigate()

  const [username, setUsername] = useState(user?.username || '')
  const [email, setEmail] = useState(user?.email || '')
  const [isUpdating, setIsUpdating] = useState(false)
  const [updateMsg, setUpdateMsg] = useState<string | null>(null)

  // Delete modal
  const [deleteModalOpen, setDeleteModalOpen] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)
  const [deleteConfirmText, setDeleteConfirmText] = useState('')

  const handleUpdateAccount = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsUpdating(true)
    setUpdateMsg(null)
    try {
      await updateProfile({
        username: username || null,
        email: email || undefined,
      })
      setUpdateMsg('Account updated successfully.')
      setTimeout(() => setUpdateMsg(null), 3000)
    } catch {
      setUpdateMsg('Failed to update account details. Username or email may be taken.')
    } finally {
      setIsUpdating(false)
    }
  }

  const handleDeleteAccount = async () => {
    if (deleteConfirmText !== 'DELETE') return
    setIsDeleting(true)
    try {
      await authApi.deleteAccount()
      await logout()
      navigate('/register')
    } catch {
      console.error('Failed to delete account')
      setIsDeleting(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="border-b border-slate-200/80 pb-6">
        <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950">Account Settings</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Manage your personal credentials, development mock preferences, and data privacy controls.
        </p>
      </div>

      {updateMsg && (
        <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-sm text-emerald-800 flex items-center gap-2">
          <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
          <span>{updateMsg}</span>
        </div>
      )}

      {/* 1. Profile Information */}
      <Card className="border-slate-200 shadow-card">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="text-base flex items-center gap-2">
              <User className="w-4 h-4 text-brand-600" />
              <span>Personal Identity & Credentials</span>
            </CardTitle>
            <Badge variant="primary">ID: {user?.id.slice(0, 8)}...</Badge>
          </div>
          <CardDescription className="text-xs">
            Update your public display name and contact email address.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleUpdateAccount} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Input
                label="Display Username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
              <Input
                label="Email Address"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div className="flex items-center justify-between pt-2 border-t border-slate-100">
              <span className="text-xs text-slate-400">
                Registered on {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
              </span>
              <Button
                type="submit"
                variant="primary"
                size="sm"
                isLoading={isUpdating}
                leftIcon={<Save className="w-4 h-4" />}
              >
                Save Changes
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* 2. Developer Mock Mode Toggle */}
      <Card className="border-slate-200">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="text-base flex items-center gap-2">
              <Settings className="w-4 h-4 text-slate-600" />
              <span>Development Mock Mode</span>
            </CardTitle>
            <Badge variant={isMockMode ? 'warning' : 'success'}>
              {isMockMode ? 'Mock Mode Enabled' : 'Live Backend Mode'}
            </Badge>
          </div>
          <CardDescription className="text-xs">
            Allows isolated local frontend testing even when the PostgreSQL server or ML backend is temporarily offline.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold text-navy-900">
                Simulate API Responses Locally
              </p>
              <p className="text-xs text-slate-500 mt-0.5">
                Clearly displays simulated banners across the UI when active. Never blends with production metrics.
              </p>
            </div>
            <button
              onClick={toggleMockMode}
              className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700 transition-colors"
            >
              {isMockMode ? (
                <>
                  <ToggleRight className="w-5 h-5 text-amber-500" />
                  <span>Disable</span>
                </>
              ) : (
                <>
                  <ToggleLeft className="w-5 h-5 text-slate-400" />
                  <span>Enable</span>
                </>
              )}
            </button>
          </div>
        </CardContent>
      </Card>

      {/* 3. Danger Zone / Account Deletion */}
      <Card className="border-red-200 bg-red-50/20">
        <CardHeader>
          <CardTitle className="text-base text-red-900 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-red-600" />
            <span>Danger Zone — GDPR Right to Erasure</span>
          </CardTitle>
          <CardDescription className="text-xs text-red-700">
            Permanently delete your user account, comfort profile, onboarding chats, and historical assessments.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between pt-1">
            <p className="text-xs text-slate-600 max-w-md">
              Deleting your account initiates cascading database deletion. All personal records are purged permanently and cannot be recovered.
            </p>
            <Button
              variant="danger"
              size="sm"
              onClick={() => setDeleteModalOpen(true)}
              leftIcon={<Trash2 className="w-4 h-4" />}
            >
              Delete Account
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={deleteModalOpen}
        onClose={() => setDeleteModalOpen(false)}
        title="Permanently Delete CrowdSense Account?"
        description="This action is irreversible and purges all personal data across the database."
      >
        <div className="space-y-4">
          <div className="p-3.5 rounded-xl bg-red-50 border border-red-200 text-xs text-red-800 space-y-1">
            <p className="font-semibold flex items-center gap-1.5">
              <AlertTriangle className="w-4 h-4 text-red-600 shrink-0" />
              <span>Warning: Immediate Cascading Deletion</span>
            </p>
            <p>
              Your user credentials, comfort profiles, conversations, and feedback will be removed permanently.
            </p>
          </div>

          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-700">
              Type <strong>DELETE</strong> to confirm:
            </label>
            <Input
              type="text"
              placeholder="DELETE"
              value={deleteConfirmText}
              onChange={(e) => setDeleteConfirmText(e.target.value)}
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" size="sm" onClick={() => setDeleteModalOpen(false)}>
              Cancel
            </Button>
            <Button
              variant="danger"
              size="sm"
              disabled={deleteConfirmText !== 'DELETE' || isDeleting}
              isLoading={isDeleting}
              onClick={handleDeleteAccount}
            >
              Confirm Account Deletion
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
