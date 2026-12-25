import { useState, useRef, useEffect } from 'react'
import { MessageCircle, Send, Loader2 } from 'lucide-react'
import Panel from './Panel'
import { sendChatMessage } from '../lib/api'

export default function ChatPanel({ open, onClose, jobId }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)
  const scrollRef = useRef(null)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, sending])

  async function handleSend() {
    const text = input.trim()
    if (!text || sending || !jobId) return
    setInput('')
    setError(null)
    setMessages((m) => [...m, { role: 'user', content: text }])
    setSending(true)
    try {
      const res = await sendChatMessage(jobId, text)
      setMessages((m) => [...m, { role: 'assistant', content: res.answer }])
    } catch (e) {
      setError(e.message || 'Something went wrong answering that.')
    } finally {
      setSending(false)
    }
  }

  return (
    <Panel
      title="Ask about this paper"
      icon={<MessageCircle size={17} className="text-bronze" />}
      open={open}
      onClose={onClose}
    >
      <div className="flex flex-col h-full">
        <div ref={scrollRef} className="flex-1 overflow-y-auto scrollbar-thin px-6 py-6 space-y-4">
          {messages.length === 0 && (
            <p className="font-body text-sm text-slate leading-relaxed">
              Ask anything about this paper — its claims, its evidence, or a passage you want
              explained. Answers are grounded strictly in the paper and its sources.
            </p>
          )}
          {messages.map((m, i) => (
            <div
              key={i}
              className={`font-body text-[14px] leading-relaxed rounded-sm px-4 py-3 max-w-[92%] border ${
                m.role === 'user'
                  ? 'bg-surface border-hairline text-ink ml-auto'
                  : 'bg-canvas border-hairline text-ink-soft'
              }`}
            >
              {m.content}
            </div>
          ))}
          {sending && (
            <div className="flex items-center gap-2 text-slate font-mono text-[11px] uppercase tracking-wide">
              <Loader2 size={13} className="animate-spin" />
              thinking
            </div>
          )}
          {error && <p className="font-body text-[13px] text-crimson">{error}</p>}
        </div>

        <div className="border-t border-hairline p-4">
          <div className="flex items-end gap-2">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  handleSend()
                }
              }}
              rows={1}
              placeholder="Ask a question…"
              className="flex-1 resize-none bg-surface text-ink placeholder:text-slate-light border border-hairline
                         rounded-sm px-3.5 py-2.5 font-body text-[14px] focus:outline-none
                         focus:ring-2 focus:ring-bronze focus:border-transparent max-h-28"
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || sending}
              aria-label="Send message"
              className="bg-ink text-white rounded-sm p-2.5 disabled:opacity-40 disabled:cursor-not-allowed
                         hover:bg-ink-soft transition-colors shrink-0"
            >
              <Send size={16} strokeWidth={2.25} />
            </button>
          </div>
        </div>
      </div>
    </Panel>
  )
}
