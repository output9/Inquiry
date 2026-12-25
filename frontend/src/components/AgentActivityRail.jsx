import { stageMeta, STAGE_PEN } from '../lib/stages'

const PEN_COLOR = {
  graphite: 'text-ink-soft',
  crimson: 'text-crimson',
  verdigris: 'text-verdigris',
  gold: 'text-bronze',
}

const DOT_COLOR = {
  graphite: 'bg-ink-soft',
  crimson: 'bg-crimson',
  verdigris: 'bg-verdigris',
  gold: 'bg-bronze',
}

function tagFor(entry) {
  const pen = STAGE_PEN[entry.stage]
  const roundPart = entry.round ? `R${entry.round} \u00b7 ` : ''
  return { text: `${roundPart}${stageMeta(entry.stage).label}`, colorClass: pen ? PEN_COLOR[pen] : 'text-slate' }
}

export default function AgentActivityRail({ log, status }) {
  return (
    <div className="relative pl-6">
      <div className="absolute left-[7px] top-1 bottom-1 w-px bg-hairline" />

      <div className="flex flex-col gap-5">
        {log.map((entry, i) => {
          const isLatest = i === log.length - 1
          const isLive = isLatest && status === 'running'
          const pen = STAGE_PEN[entry.stage]
          const { text, colorClass } = tagFor(entry)
          const meta = stageMeta(entry.stage)
          const dotColor = isLive ? (pen ? DOT_COLOR[pen] : 'bg-bronze') : 'bg-slate-light'

          return (
            <div key={i} className="relative animate-fade-in-up">
              <span
                className={`absolute -left-6 top-1.5 w-[9px] h-[9px] rounded-full ring-2 ring-canvas
                  ${dotColor} ${isLive ? 'animate-pulse-dot' : ''}`}
              />
              <div className={`font-mono text-[11px] tracking-wide uppercase ${colorClass} ${isLive ? '' : 'opacity-60'}`}>
                {text}
              </div>
              <div className={`font-display italic text-[15px] leading-snug mt-0.5 ${isLive ? 'text-ink' : 'text-slate'}`}>
                {meta.verb}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
