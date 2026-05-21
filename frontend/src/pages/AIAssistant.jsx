import React, { useEffect, useState } from 'react'
import axios from 'axios'

const QUICK_PROMPTS = [
  'What is the penalty for no helmet on a two-wheeler?',
  'Explain the challan process for drunk driving.',
  'How do I verify a traffic challan authenticity?',
  'What are seat belt rules for cars?',
  'Show me common bike traffic violations and fines.',
]

export default function AIAssistant({ token }) {
  const [question, setQuestion] = useState('')
  const [language, setLanguage] = useState('en')
  const [messages, setMessages] = useState([])
  const [structuredResponse, setStructuredResponse] = useState(null)
  const [topMatches, setTopMatches] = useState([])
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [voiceSupported, setVoiceSupported] = useState(false)

  useEffect(() => {
    setVoiceSupported(typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition))
  }, [])

  const askAI = async (promptText) => {
    const prompt = promptText || question.trim()
    if (!prompt) return

    setMessages((prev) => [...prev, { role: 'user', text: prompt }])
    setLoading(true)
    try {
      const response = await axios.post(
        '/api/ai-assistant',
        { question: prompt, session_id: sessionId, language },
        { headers: { Authorization: `Bearer ${token}` } }
      )

      const answer = response.data.answer || 'Current AI service is unavailable.'
      setStructuredResponse(response.data.structured_response || null)
      setTopMatches(response.data.matches || [])
      setSessionId(response.data.session_id || sessionId)
      setMessages((prev) => [...prev, { role: 'assistant', text: answer }])
      setQuestion('')
    } catch (error) {
      const message = error.response?.data?.error || error.message
      setMessages((prev) => [...prev, { role: 'assistant', text: `Error: ${message}` }])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      askAI()
    }
  }

  const startVoice = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) return
    const recognition = new SpeechRecognition()
    recognition.lang = 'en-US'
    recognition.interimResults = false
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript
      setQuestion(transcript)
    }
    recognition.onerror = () => {
      // ignore voice errors gracefully
    }
    recognition.start()
  }

  return (
    <section className="space-y-6">
      <div className="glass-card p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">AI Legal Assistant</p>
            <h2 className="mt-3 text-2xl font-semibold text-white">Smart law guidance powered by secure AI.</h2>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-300">
            Voice Input: {voiceSupported ? 'Ready' : 'Unsupported'}
          </div>
        </div>

        <div className="mt-6 space-y-6">
          <div className="grid gap-4 lg:grid-cols-[1.25fr_0.75fr]">
            <div className="space-y-4">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <label className="text-sm text-gray-400">Response Language</label>
                <div className="flex gap-3 rounded-3xl border border-white/10 bg-[#03111f]/90 p-2">
                  <button
                    type="button"
                    className={`rounded-full px-4 py-2 text-sm ${language === 'en' ? 'bg-cyan-400 text-slate-950' : 'bg-white/5 text-gray-300'}`}
                    onClick={() => setLanguage('en')}
                  >
                    English
                  </button>
                  <button
                    type="button"
                    className={`rounded-full px-4 py-2 text-sm ${language === 'hi' ? 'bg-cyan-400 text-slate-950' : 'bg-white/5 text-gray-300'}`}
                    onClick={() => setLanguage('hi')}
                  >
                    हिंदी
                  </button>
                  <button
                    type="button"
                    className={`rounded-full px-4 py-2 text-sm ${language === 'ta' ? 'bg-cyan-400 text-slate-950' : 'bg-white/5 text-gray-300'}`}
                    onClick={() => setLanguage('ta')}
                  >
                    தமிழ்
                  </button>
                </div>
              </div>

              <textarea
                className="input-glass w-full min-h-[180px] resize-none rounded-3xl border border-white/10 p-4 text-sm text-white outline-none transition focus:border-cyan-300/60"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask the command center about traffic law, challan fines, helmet compliance, or emergency dispatch protocols."
              />

              <div className="flex flex-wrap items-center gap-3">
                <button
                  onClick={() => askAI()}
                  className="rounded-3xl bg-gradient-to-r from-cyan-400 to-blue-500 px-6 py-3 text-sm font-semibold text-slate-950 transition hover:scale-[1.01]"
                >
                  {loading ? 'Analyzing...' : 'Request Insight'}
                </button>
                <button
                  type="button"
                  onClick={startVoice}
                  className="rounded-3xl border border-white/10 bg-white/5 px-5 py-3 text-sm text-gray-200 transition hover:border-cyan-300/40"
                  disabled={!voiceSupported}
                >
                  {voiceSupported ? 'Voice Input' : 'Voice Unavailable'}
                </button>
              </div>

              <div className="rounded-[2rem] border border-white/10 bg-[#020d1d]/95 p-6 shadow-glow">
                <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Quick prompts</p>
                <div className="mt-4 flex flex-wrap gap-3">
                  {QUICK_PROMPTS.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      className="rounded-3xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-gray-200 transition hover:border-cyan-300/50"
                      onClick={() => askAI(prompt)}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="rounded-[2rem] border border-white/10 bg-[#020d1d]/95 p-5 shadow-glow">
              <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Insights snapshot</p>
              <div className="mt-4 space-y-4">
                {structuredResponse ? (
                  <div className="space-y-3 rounded-3xl border border-cyan-400/10 bg-white/5 p-5">
                    <h3 className="text-base font-semibold text-white">Structured legal summary</h3>
                    {Object.entries(structuredResponse).map(([label, value]) => (
                      <div key={label} className="flex items-start gap-3 text-sm text-gray-200">
                        <span className="min-w-[120px] font-semibold text-cyan-200">{label}</span>
                        <span className="whitespace-pre-wrap">{value}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-400">Structured law entries will appear here once you ask a legal question.</p>
                )}

                {topMatches.length > 0 && (
                  <div className="rounded-3xl border border-white/10 bg-white/5 p-4">
                    <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Top matches</p>
                    <ul className="mt-3 space-y-3">
                      {topMatches.map((item, index) => (
                        <li key={index} className="rounded-3xl border border-white/10 bg-[#02131f] p-4 text-sm text-gray-200">
                          <p className="font-semibold text-white">{item.violation_name}</p>
                          <p>{item.law_name} • Section {item.section_number}</p>
                          <p className="mt-2 text-sm text-cyan-200">Fine: {item.fine_amount}</p>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="rounded-[2rem] border border-white/10 bg-[#020d1d]/95 p-5 shadow-glow">
            <p className="text-sm uppercase tracking-[0.25em] text-gray-400">Live assistant feed</p>
            <div className="mt-6 space-y-4">
              {messages.length ? (
                messages.map((message, index) => (
                  <div key={index} className="flex items-start gap-4">
                    {message.role === 'assistant' ? (
                      <div className="flex-shrink-0">
                        <div className="h-12 w-12 rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 p-1 shadow-glow">
                          <div className="h-full w-full rounded-full bg-[#071827] flex items-center justify-center text-sm font-semibold text-white text-center">AI</div>
                        </div>
                      </div>
                    ) : (
                      <div className="flex-shrink-0">
                        <div className="h-10 w-10 rounded-full bg-white/5 flex items-center justify-center text-sm text-cyan-200">U</div>
                      </div>
                    )}
                    <div className={`rounded-3xl p-4 w-full ${message.role === 'user' ? 'bg-white/5 border border-cyan-400/10 text-cyan-100' : 'bg-[#071827] border border-white/10 text-gray-200'}`}>
                      <p className="text-xs uppercase tracking-[0.3em] text-gray-400">{message.role}</p>
                      <p className="mt-2 whitespace-pre-wrap text-sm leading-6">{message.text}</p>
                    </div>
                  </div>
                ))
              ) : (
                <div className="rounded-3xl border border-dashed border-white/10 bg-white/5 p-6 text-sm text-gray-400">
                  Ask about a traffic violation, challan fine, or emergency protocol to receive an AI-powered summary.
                </div>
              )}
              {loading && (
                <div className="flex items-center gap-3">
                  <div className="h-12 w-12 rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 p-1 shadow-glow">
                    <div className="h-full w-full rounded-full bg-[#071827] flex items-center justify-center text-sm font-semibold text-white">AI</div>
                  </div>
                  <div className="rounded-3xl bg-[#071827] p-3">
                    <div className="flex items-end gap-1">
                      <span className="h-2 w-2 rounded-full bg-cyan-300 animate-pulse" />
                      <span className="h-2 w-2 rounded-full bg-cyan-300 animate-pulse delay-75" />
                      <span className="h-2 w-2 rounded-full bg-cyan-300 animate-pulse delay-150" />
                    </div>
                    <p className="mt-2 text-xs text-gray-400">AI is composing a response…</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
