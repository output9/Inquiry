import { NotebookText } from 'lucide-react'
import Panel from './Panel'

function parseNumberedPoints(text) {
  if (!text) return []
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => line.replace(/^\d+[.)]\s*/, ''))
}

function parseBibliography(text) {
  if (!text) return []
  return text
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line.startsWith('-'))
    .map((line) => {
      const cleaned = line.replace(/^-\s*/, '')
      const match = cleaned.match(/^(.*?)\s*\((https?:\/\/[^\s)]+)\)/)
      if (match) return { title: match[1].trim(), url: match[2].trim() }
      return { title: cleaned, url: null }
    })
}

export default function NotesPanel({ open, onClose, notes }) {
  const points = parseNumberedPoints(notes?.summary_points)
  const sources = parseBibliography(notes?.bibliography)

  return (
    <Panel
      title="Notes"
      icon={<NotebookText size={17} className="text-bronze" />}
      open={open}
      onClose={onClose}
    >
      <div className="px-6 py-6">
        {!notes ? (
          <p className="font-body text-sm text-slate">Notes will appear once the manuscript is ready.</p>
        ) : (
          <>
            <p className="font-mono text-[10.5px] uppercase tracking-[0.16em] text-slate mb-4">
              What the paper argues
            </p>
            <ol className="space-y-4 mb-10">
              {points.map((point, i) => (
                <li key={i} className="flex gap-3 font-body text-[14px] leading-relaxed text-ink-soft">
                  <span className="font-mono text-bronze text-[12px] pt-0.5 shrink-0">{String(i + 1).padStart(2, '0')}</span>
                  <span>{point}</span>
                </li>
              ))}
            </ol>

            <p className="font-mono text-[10.5px] uppercase tracking-[0.16em] text-slate mb-4">
              Bibliography
            </p>
            <ul className="space-y-3">
              {sources.map((s, i) => (
                <li key={i} className="font-body text-[13.5px] leading-snug">
                  {s.url ? (
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-verdigris hover:text-verdigris/80 underline decoration-verdigris/25 underline-offset-2"
                    >
                      {s.title}
                    </a>
                  ) : (
                    <span className="text-ink-soft">{s.title}</span>
                  )}
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </Panel>
  )
}
