import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { onboardingApi } from '../../services/onboarding.api'
import { useAuth } from '../../context/AuthContext'
import { Button } from '../../components/ui/Button'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import {
  Send,
  Loader2,
  CheckCircle2,
  Sparkles,
  Bot,
  User as UserIcon,
} from 'lucide-react'

interface Message {
  id: string
  role: 'assistant' | 'user'
  text: string
  options?: Array<{ value: string; label: string; description?: string }>
}

export const ConversationalOnboardingPage: React.FC = () => {
  const { user } = useAuth()
  const navigate = useNavigate()

  const [conversationId, setConversationId] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [inputText, setInputText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isInitializing, setIsInitializing] = useState(true)
  const [progress, setProgress] = useState(10)
  const [isCompleted, setIsCompleted] = useState(false)

  const chatEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  // Initialize Onboarding Conversation on Mount
  useEffect(() => {
    const initOnboarding = async () => {
      try {
        const response = await onboardingApi.start({ user_id: user?.id })
        setConversationId(response.conversation_id)
        setProgress(response.progress_percentage || 15)

        const initialMsgs: Message[] = [
          {
            id: 'init-1',
            role: 'assistant',
            text: response.initial_message,
          },
        ]

        if (response.current_question_text) {
          initialMsgs.push({
            id: 'init-2',
            role: 'assistant',
            text: response.current_question_text,
            options: response.options,
          })
        }

        setMessages(initialMsgs)
      } catch (err) {
        console.error('Failed to initialize onboarding:', err)
      } finally {
        setIsInitializing(false)
      }
    }

    initOnboarding()
  }, [user?.id])

  const handleSendMessage = async (textToSend: string) => {
    if (!textToSend.trim() || !conversationId || isLoading) return

    const userMsg: Message = {
      id: 'usr-' + Date.now(),
      role: 'user',
      text: textToSend,
    }

    setMessages((prev) => [...prev, userMsg])
    setInputText('')
    setIsLoading(true)

    try {
      const response = await onboardingApi.chat({
        conversation_id: conversationId,
        user_text: textToSend,
      })

      setProgress(response.progress_percentage)

      const assistantMsg: Message = {
        id: 'ast-' + Date.now(),
        role: 'assistant',
        text: response.assistant_reply || response.next_question_text || 'Understood.',
        options: response.options,
      }

      setMessages((prev) => [...prev, assistantMsg])

      if (response.is_finished) {
        setIsCompleted(true)
      }
    } catch (err) {
      console.error('Failed to send onboarding response:', err)
      setMessages((prev) => [
        ...prev,
        {
          id: 'err-' + Date.now(),
          role: 'assistant',
          text: 'I could not process that response. Please try again or select one of the suggested options.',
        },
      ])
    } finally {
      setIsLoading(false)
    }
  }

  const handleCompleteAndProceed = async () => {
    if (conversationId) {
      try {
        await onboardingApi.complete(conversationId)
      } catch {
        // continue even if already completed
      }
    }
    navigate('/dashboard')
  }

  if (isInitializing) {
    return (
      <div className="min-h-[500px] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-8 h-8 animate-spin text-brand-600" />
        <p className="text-sm font-medium text-slate-500">Starting your comfort consultation...</p>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header with Progress Bar */}
      <Card className="border-slate-200">
        <CardHeader className="pb-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <Badge variant="primary">
                  <Sparkles className="w-3.5 h-3.5" />
                  <span>Onboarding Consultation</span>
                </Badge>
                {isCompleted && <Badge variant="success">Profile Complete</Badge>}
              </div>
              <CardTitle className="text-xl mt-1 text-navy-950">
                Personalized Crowd Comfort Profiling
              </CardTitle>
              <CardDescription>
                Answer these brief questions so CrowdSense can tailor venue recommendations to your comfort preferences.
              </CardDescription>
            </div>
            <div className="text-right sm:w-48">
              <span className="text-xs font-semibold text-brand-700">{progress}% Completed</span>
              <div className="w-full h-2 bg-slate-100 rounded-full mt-1 overflow-hidden border border-slate-200/60">
                <div
                  className="h-full bg-brand-600 rounded-full transition-all duration-500"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Chat Dialogue History Container */}
      <Card className="h-[520px] flex flex-col border-slate-200 shadow-card overflow-hidden">
        <CardContent className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex items-start gap-3 ${
                msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'
              }`}
            >
              {/* Avatar */}
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 text-xs font-bold ${
                  msg.role === 'user'
                    ? 'bg-slate-900 text-white'
                    : 'bg-brand-600 text-white shadow-sm'
                }`}
              >
                {msg.role === 'user' ? <UserIcon className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>

              {/* Message Bubble */}
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  msg.role === 'user'
                    ? 'bg-brand-600 text-white rounded-tr-none'
                    : 'bg-slate-100 text-slate-800 rounded-tl-none border border-slate-200/60'
                }`}
              >
                <p>{msg.text}</p>

                {/* Clickable Quick Option Pills (Assistant Only) */}
                {msg.options && msg.options.length > 0 && !isCompleted && (
                  <div className="mt-3 pt-3 border-t border-slate-200/60 space-y-2">
                    <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                      Suggested Options:
                    </p>
                    <div className="flex flex-col gap-1.5">
                      {msg.options.map((opt) => (
                        <button
                          key={opt.value}
                          onClick={() => handleSendMessage(opt.label)}
                          disabled={isLoading}
                          className="text-left px-3 py-2 rounded-lg bg-white hover:bg-brand-50 hover:text-brand-700 text-slate-700 border border-slate-200 text-xs font-medium transition-all shadow-subtle active:scale-[0.99] disabled:opacity-50"
                        >
                          <span className="font-semibold block">{opt.label}</span>
                          {opt.description && (
                            <span className="text-[11px] text-slate-500 block mt-0.5">
                              {opt.description}
                            </span>
                          )}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* Typing Indicator */}
          {isLoading && (
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-brand-600 text-white flex items-center justify-center text-xs">
                <Bot className="w-4 h-4" />
              </div>
              <div className="rounded-2xl rounded-tl-none px-4 py-3 bg-slate-100 text-slate-500 text-xs flex items-center gap-2">
                <Loader2 className="w-3.5 h-3.5 animate-spin text-brand-600" />
                <span>Assistant is evaluating your preference...</span>
              </div>
            </div>
          )}

          <div ref={chatEndRef} />
        </CardContent>

        {/* Input Bar or Completion Banner */}
        <div className="p-4 border-t border-slate-100 bg-white">
          {isCompleted ? (
            <div className="flex flex-col sm:flex-row items-center justify-between p-3 rounded-xl bg-emerald-50 border border-emerald-200 gap-3">
              <div className="flex items-center gap-2.5 text-emerald-800 text-sm">
                <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
                <span>
                  <strong>Consultation Complete!</strong> Your personalized sensory profile has been saved.
                </span>
              </div>
              <Button
                variant="primary"
                size="sm"
                onClick={handleCompleteAndProceed}
                className="bg-emerald-600 hover:bg-emerald-700 shrink-0"
              >
                Go to Dashboard
              </Button>
            </div>
          ) : (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                handleSendMessage(inputText)
              }}
              className="flex items-center gap-2"
            >
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                placeholder="Type your response or select an option above..."
                disabled={isLoading}
                className="flex-1 h-11 px-4 rounded-xl border border-slate-300 text-sm placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-brand-500 disabled:opacity-50"
              />
              <Button
                type="submit"
                variant="primary"
                size="md"
                className="h-11 px-5"
                disabled={isLoading || !inputText.trim()}
                leftIcon={<Send className="w-4 h-4" />}
              >
                Send
              </Button>
            </form>
          )}
        </div>
      </Card>
    </div>
  )
}
