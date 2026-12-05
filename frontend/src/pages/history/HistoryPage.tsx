import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { comfortApi } from '../../services/comfort.api'
import { feedbackApi } from '../../services/feedback.api'
import { destinationsApi } from '../../services/destinations.api'
import { useAuth } from '../../context/AuthContext'
import { Card, CardContent } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { Modal } from '../../components/ui/Modal'
import { EmptyState } from '../../components/feedback/EmptyState'
import { Skeleton } from '../../components/ui/Skeleton'
import {
  MessageSquare,
  Trash2,
} from 'lucide-react'
import type { FeedbackSubmitRequest } from '../../types/feedback'

export const HistoryPage: React.FC = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()

  // Tabs: 'assessments' | 'feedback' | 'bookmarks'
  const [activeTab, setActiveTab] = useState<'assessments' | 'feedback' | 'bookmarks'>('assessments')

  // Feedback Modal
  const [feedbackModalOpen, setFeedbackModalOpen] = useState(false)
  const [feedbackDest, setFeedbackDest] = useState('Grafton Street')
  const [feedbackExp, setFeedbackExp] = useState<'very_pleasant' | 'acceptable' | 'stressful' | 'overwhelming'>('acceptable')
  const [feedbackComment, setFeedbackComment] = useState('')

  // 1. Fetch Assessment History
  const { data: history = [], isLoading: isLoadingHistory } = useQuery({
    queryKey: ['comfort-history'],
    queryFn: () => comfortApi.getHistory(30, 0),
  })

  // 2. Fetch User Feedback History
  const { data: feedbackList = [], isLoading: isLoadingFeedback } = useQuery({
    queryKey: ['feedback-history', user?.id],
    queryFn: () => feedbackApi.getHistory(user?.id || ''),
    enabled: !!user?.id,
  })

  // 3. Fetch Bookmarked Destinations
  const { data: savedList = [], isLoading: isLoadingSaved } = useQuery({
    queryKey: ['saved-destinations'],
    queryFn: () => destinationsApi.listSaved(),
  })

  // 4. Remove bookmark mutation
  const removeBookmarkMutation = useMutation({
    mutationFn: (id: string) => destinationsApi.removeSaved(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['saved-destinations'] })
    },
  })

  // 5. Submit feedback mutation
  const submitFeedbackMutation = useMutation({
    mutationFn: (data: FeedbackSubmitRequest) => feedbackApi.submit(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['feedback-history', user?.id] })
      setFeedbackModalOpen(false)
      setFeedbackComment('')
    },
  })

  const handleSubmitFeedback = (e: React.FormEvent) => {
    e.preventDefault()
    submitFeedbackMutation.mutate({
      user_id: user?.id,
      destination_name: feedbackDest,
      reported_experience: feedbackExp,
      free_text_comment: feedbackComment,
      consent_for_model_tuning: true,
    })
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200/80 pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-navy-950">
            History & Personal Records
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Review past comfort assessments, submitted post-visit feedback, and bookmarked corridors.
          </p>
        </div>

        <Button
          variant="primary"
          size="sm"
          onClick={() => setFeedbackModalOpen(true)}
          leftIcon={<MessageSquare className="w-4 h-4" />}
        >
          Submit Visit Feedback
        </Button>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 pb-2">
        <button
          onClick={() => setActiveTab('assessments')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
            activeTab === 'assessments'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          Assessment History ({history.length})
        </button>
        <button
          onClick={() => setActiveTab('feedback')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
            activeTab === 'feedback'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          My Feedback ({feedbackList.length})
        </button>
        <button
          onClick={() => setActiveTab('bookmarks')}
          className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
            activeTab === 'bookmarks'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 hover:bg-slate-100'
          }`}
        >
          Saved Corridors ({savedList.length})
        </button>
      </div>

      {/* Tab 1: Assessment History */}
      {activeTab === 'assessments' && (
        <div className="space-y-4">
          {isLoadingHistory ? (
            <div className="space-y-3">
              <Skeleton className="h-20 w-full rounded-xl" />
              <Skeleton className="h-20 w-full rounded-xl" />
            </div>
          ) : history.length === 0 ? (
            <EmptyState
              title="No assessment history logged"
              description="Evaluations you perform on the Comfort Assessment page will be permanently logged here."
            />
          ) : (
            <div className="space-y-3">
              {history.map((record) => (
                <Card key={record.id} className="hover:border-slate-300 transition-colors">
                  <CardContent className="p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-sm text-navy-950">
                          {record.destination_reference}
                        </span>
                        <Badge
                          variant={
                            record.assessment_status === 'comfortable'
                              ? 'success'
                              : record.assessment_status === 'acceptable'
                              ? 'warning'
                              : 'danger'
                          }
                          size="sm"
                        >
                          {record.assessment_status}
                        </Badge>
                      </div>
                      <p className="text-xs text-slate-500">
                        Activity: <span className="capitalize font-semibold text-slate-700">{record.activity_type}</span> • Match Index: <strong className="text-brand-700">{Math.round(record.preference_match_score)}/100</strong> • Assessed on {new Date(record.created_at).toLocaleString()}
                      </p>
                      {record.reasons && record.reasons.length > 0 && (
                        <p className="text-xs text-slate-600 italic">
                          "{record.reasons[0]}"
                        </p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: User Feedback */}
      {activeTab === 'feedback' && (
        <div className="space-y-4">
          {isLoadingFeedback ? (
            <div className="space-y-3">
              <Skeleton className="h-20 w-full rounded-xl" />
            </div>
          ) : feedbackList.length === 0 ? (
            <EmptyState
              title="No feedback submitted yet"
              description="Help tune personalized predictions by submitting your actual crowd impression after visiting a destination."
              action={
                <Button variant="primary" size="sm" onClick={() => setFeedbackModalOpen(true)}>
                  Submit Feedback
                </Button>
              }
            />
          ) : (
            <div className="space-y-3">
              {feedbackList.map((item, i) => (
                <Card key={i}>
                  <CardContent className="p-4 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm text-navy-950">
                        {String(item.destination_name || 'Corridor')}
                      </span>
                      <Badge variant="neutral" size="sm">
                        Experience: {String(item.reported_experience || 'acceptable')}
                      </Badge>
                    </div>
                    {Boolean(item.free_text_comment) && (
                      <p className="text-xs text-slate-600 bg-slate-50 p-2.5 rounded-lg border border-slate-100">
                        "{String(item.free_text_comment)}"
                      </p>
                    )}
                    <p className="text-[11px] text-slate-400">
                      Logged {item.created_at ? new Date(String(item.created_at)).toLocaleString() : 'Recently'}
                    </p>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Saved Destinations */}
      {activeTab === 'bookmarks' && (
        <div className="space-y-4">
          {isLoadingSaved ? (
            <div className="space-y-3">
              <Skeleton className="h-16 w-full rounded-xl" />
            </div>
          ) : savedList.length === 0 ? (
            <EmptyState
              title="No bookmarked corridors"
              description="Save frequently visited Dublin destinations from the Explorer page for one-click access."
            />
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
              {savedList.map((saved) => (
                <Card key={saved.id} className="p-4 flex items-center justify-between">
                  <div className="space-y-0.5">
                    <p className="font-bold text-sm text-navy-950">
                      {saved.destination_reference}
                    </p>
                    <p className="text-[11px] text-slate-400">
                      Saved {new Date(saved.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <button
                    onClick={() => removeBookmarkMutation.mutate(saved.id)}
                    disabled={removeBookmarkMutation.isPending}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition-colors"
                    title="Remove Bookmark"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Feedback Submission Modal */}
      <Modal
        isOpen={feedbackModalOpen}
        onClose={() => setFeedbackModalOpen(false)}
        title="Submit Post-Visit Crowd Feedback"
        description="Share your real-world perception after visiting a Dublin pedestrian corridor."
      >
        <form onSubmit={handleSubmitFeedback} className="space-y-4">
          <div className="space-y-1">
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Destination Visited
            </label>
            <input
              type="text"
              value={feedbackDest}
              onChange={(e) => setFeedbackDest(e.target.value)}
              placeholder="e.g. Grafton Street"
              required
              className="w-full h-10 px-3 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div className="space-y-1">
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Reported Comfort Experience
            </label>
            <select
              value={feedbackExp}
              onChange={(e) => setFeedbackExp(e.target.value as 'acceptable')}
              className="w-full h-10 px-3 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 bg-white"
            >
              <option value="very_pleasant">Very Pleasant (Plentiful space & quiet)</option>
              <option value="acceptable">Acceptable (Manageable everyday activity)</option>
              <option value="stressful">Stressful (Dense crowds / limited buffer)</option>
              <option value="overwhelming">Overwhelming (High stress / impassable)</option>
            </select>
          </div>

          <div className="space-y-1">
            <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
              Comments (Optional)
            </label>
            <textarea
              rows={3}
              value={feedbackComment}
              onChange={(e) => setFeedbackComment(e.target.value)}
              placeholder="e.g. Street performers made the middle corridor very narrow..."
              className="w-full p-3 rounded-lg border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setFeedbackModalOpen(false)}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="primary"
              size="sm"
              isLoading={submitFeedbackMutation.isPending}
            >
              Submit Feedback
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
