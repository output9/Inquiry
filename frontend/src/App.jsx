import { useState, useCallback, useRef } from 'react'
import Header from './components/Header'
import TopicInput from './components/TopicInput'
import AgentActivityRail from './components/AgentActivityRail'
import ManuscriptView from './components/ManuscriptView'
import NotesPanel from './components/NotesPanel'
import ChatPanel from './components/ChatPanel'
import { startResearch, streamProgress, getResult, getNotes } from './lib/api'
import { NotebookText, MessageCircle, RotateCcw, ShieldCheck } from 'lucide-react'

export default function App() {
  const [phase, setPhase] = useState('idle') // idle | running | complete | error
  const [jobId, setJobId] = useState(null)
  const [log, setLog] = useState([])
  const [status, setStatus] = useState(null)
  const [paper, setPaper] = useState(null)
  const [evaluation, setEvaluation] = useState(null)
  const [notes, setNotes] = useState(null)
  const [errorMsg, setErrorMsg] = useState(null)
  const [notesOpen, setNotesOpen] = useState(false)
  const [chatOpen, setChatOpen] = useState(false)
  const stopStream = useRef(null)

  const handleSubmit = useCallback(async (topic) => {
    setPhase('running')
    setLog([])
    setPaper(null)
    setEvaluation(null)
    setNotes(null)
    setErrorMsg(null)

    try {
      const { job_id } = await startResearch(topic)
      setJobId(job_id)

      stopStream.current = streamProgress(
        job_id,
        async (event) => {
          setStatus(event.status)
          setLog((prev) => {
            const last = prev[prev.length - 1]
            if (last && last.stage === event.stage && last.round === event.round) return prev
            return [...prev, event]
          })

          if (event.status === 'complete') {
            try {
              const [result, noteData] = await Promise.all([getResult(job_id), getNotes(job_id)])
              setPaper(result.paper)
              setEvaluation(result.evaluation)
              setNotes(noteData)
              setPhase('complete')
            } catch (e) {
              setErrorMsg(e.message)
              setPhase('error')
            }
          }
          if (event.status === 'error') {
            setErrorMsg('The research pipeline hit an error partway through.')
            setPhase('error')
          }
        },
        () => {
          setErrorMsg('Lost connection to the research server.')
          setPhase((p) => (p === 'complete' ? p : 'error'))
        }
      )
    } catch (e) {
      setErrorMsg(e.message || 'Could not start the research job.')
      setPhase('error')
    }
  }, [])

  function reset() {
    stopStream.current?.()
    setPhase('idle')
    setJobId(null)
    setLog([])
    setPaper(null)
    setNotes(null)
    setEvaluation(null)
    setErrorMsg(null)
    setNotesOpen(false)
    setChatOpen(false)
  }

  return (
    <div className="min-h-screen bg-canvas flex flex-col">
      <Header />

      {phase === 'idle' && (
        <div className="hero-field flex-1 flex flex-col">
          <div className="flex-1 flex items-center justify-center py-16">
            <TopicInput onSubmit={handleSubmit} disabled={false} />
          </div>
          <footer className="text-center pb-8">
            <p className="font-mono text-[11px] text-slate-light tracking-wide">
              Built with LangChain, Gemini, ChromaDB, and FastAPI
            </p>
          </footer>
        </div>
      )}

      {(phase === 'running' || phase === 'complete' || phase === 'error') && (
        <main className="max-w-5xl mx-auto px-6 pb-24">
          <div className="grid grid-cols-1 md:grid-cols-[220px_1fr] gap-8 md:gap-12 pt-10">
            <div className="order-2 md:order-1">
              <div className="md:sticky md:top-10">
                <p className="font-mono text-[10.5px] uppercase tracking-[0.16em] text-slate mb-5">
                  Editorial log
                </p>
                <AgentActivityRail log={log} status={status} />

                {phase !== 'running' && (
                  <button
                    onClick={reset}
                    className="mt-8 flex items-center gap-2 font-mono text-[11px] uppercase tracking-wide
                               text-slate hover:text-ink transition-colors"
                  >
                    <RotateCcw size={13} />
                    New investigation
                  </button>
                )}
              </div>
            </div>

            <div className="order-1 md:order-2 min-w-0">
              {phase === 'error' && (
                <div className="bg-crimson/5 border border-crimson/25 rounded-sm px-5 py-4 mb-6">
                  <p className="font-body text-sm text-ink">{errorMsg}</p>
                </div>
              )}

              <ManuscriptView paper={paper} status={phase} />

              {evaluation && (
                <div className="flex items-center gap-5 mt-5 px-1">
                  <div className="flex items-center gap-1.5 font-mono text-[11px] text-slate">
                    <ShieldCheck size={13} className="text-verdigris" />
                    citation accuracy {evaluation.citation_accuracy_score}/100
                  </div>
                  <div className="font-mono text-[11px] text-slate">
                    groundedness {evaluation.groundedness_score}/100
                  </div>
                </div>
              )}
            </div>
          </div>
        </main>
      )}

      {phase === 'complete' && (
        <div className="fixed bottom-6 right-6 z-30 flex flex-col gap-3">
          <button
            onClick={() => setChatOpen(true)}
            className="flex items-center gap-2 bg-ink hover:bg-ink-soft
                       text-white font-body text-sm px-4 py-3 rounded-full elevate-lg transition-colors"
          >
            <MessageCircle size={16} className="text-bronze-soft" />
            Chat
          </button>
          <button
            onClick={() => setNotesOpen(true)}
            className="flex items-center gap-2 bg-ink hover:bg-ink-soft
                       text-white font-body text-sm px-4 py-3 rounded-full elevate-lg transition-colors"
          >
            <NotebookText size={16} className="text-bronze-soft" />
            Notes
          </button>
        </div>
      )}

      <NotesPanel open={notesOpen} onClose={() => setNotesOpen(false)} notes={notes} />
      <ChatPanel open={chatOpen} onClose={() => setChatOpen(false)} jobId={jobId} />
    </div>
  )
}
