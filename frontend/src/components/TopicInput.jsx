import { useState } from 'react'
import { ArrowRight } from 'lucide-react'

const EXAMPLES = [
  'Intermittent fasting extends human lifespan',
  'Remote work reduces employee productivity',
  'Nuclear energy is the fastest path to net zero',
]

const AGENTS = [
  { label: 'Crawler', dot: 'bg-slate-light' },
  { label: 'Generator', dot: 'bg-slate-light' },
  { label: 'Reviewer', dot: 'bg-verdigris' },
  { label: 'Disprover', dot: 'bg-crimson' },
  { label: 'Evaluator', dot: 'bg-bronze' },
]

export default function TopicInput({ onSubmit, disabled }) {
  const [value, setValue] = useState('')

  function submit(topic) {
    const trimmed = topic.trim()
    if (!trimmed || disabled) return
    onSubmit(trimmed)
  }

  return (
    <div className="max-w-3xl mx-auto px-6 text-center animate-fade-in-up">
      <p className="font-mono text-[11px] uppercase tracking-[0.22em] text-bronze mb-6">
        State a claim
      </p>

      <h1 className="font-display text-[2.6rem] sm:text-[3.6rem] leading-[1.08] tracking-[-0.01em] text-ink mb-5">
        Investigate any claim,
        <br />
        <span className="text-bronze">rigorously.</span>
      </h1>

      <p className="font-body text-[16px] sm:text-[17px] text-slate max-w-xl mx-auto mb-9 leading-relaxed">
        A generator writes the case. A reviewer checks it. A disprover tries to
        tear it apart. Only what survives comes back to you.
      </p>

      <div className="flex flex-wrap justify-center gap-2 mb-10">
        {AGENTS.map((a) => (
          <span
            key={a.label}
            className="flex items-center gap-1.5 font-mono text-[11.5px] text-ink-soft
                       border border-hairline rounded-full pl-2.5 pr-3 py-1.5 bg-canvas"
          >
            <span className={`w-1.5 h-1.5 rounded-full ${a.dot}`} />
            {a.label}
          </span>
        ))}
        <span className="font-mono text-[11.5px] text-slate-light px-1 py-1.5">+ more</span>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          submit(value)
        }}
        className="flex flex-col sm:flex-row items-stretch gap-3 max-w-2xl mx-auto"
      >
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          disabled={disabled}
          placeholder="e.g. Does caffeine improve long-term memory retention?"
          className="flex-1 rounded-xl bg-canvas text-ink placeholder:text-slate-light
                     font-body text-[15px] px-5 py-4
                     border border-hairline elevate
                     focus:outline-none focus:ring-2 focus:ring-bronze focus:border-transparent
                     disabled:opacity-60 disabled:cursor-not-allowed"
        />
        <button
          type="submit"
          disabled={disabled || !value.trim()}
          className="flex items-center justify-center gap-2 rounded-xl
                     bg-ink text-white font-body text-[15px] font-medium px-7 py-4
                     hover:bg-ink-soft transition-colors disabled:opacity-40 disabled:cursor-not-allowed
                     shrink-0"
        >
          Investigate
          <ArrowRight size={16} strokeWidth={2.25} />
        </button>
      </form>

      <div className="mt-6 flex flex-wrap justify-center items-center gap-2">
        <span className="font-mono text-[11.5px] text-slate-light mr-1">Try:</span>
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            type="button"
            disabled={disabled}
            onClick={() => submit(ex)}
            className="font-mono text-[11.5px] text-ink-soft hover:text-ink bg-canvas border border-hairline
                       hover:border-bronze/50 rounded-full px-3.5 py-1.5 transition-colors
                       disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {ex}
          </button>
        ))}
      </div>
    </div>
  )
}
