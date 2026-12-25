import ReactMarkdown from 'react-markdown'
import { FileText } from 'lucide-react'

const mdComponents = {
  h1: (p) => <h1 className="font-display text-[1.9rem] leading-tight text-ink mt-1 mb-4" {...p} />,
  h2: (p) => (
    <h2
      className="font-display text-[1.35rem] leading-snug text-ink mt-9 mb-3 pb-2 border-b border-hairline"
      {...p}
    />
  ),
  h3: (p) => <h3 className="font-display text-[1.1rem] text-ink mt-6 mb-2" {...p} />,
  p: (p) => <p className="font-body text-[15.5px] leading-[1.75] text-ink-soft mb-4" {...p} />,
  strong: (p) => <strong className="font-semibold text-ink" {...p} />,
  em: (p) => <em {...p} />,
  ul: (p) => <ul className="list-disc pl-5 mb-4 space-y-1.5 text-[15px] text-ink-soft" {...p} />,
  ol: (p) => <ol className="list-decimal pl-5 mb-4 space-y-1.5 text-[15px] text-ink-soft" {...p} />,
  li: (p) => <li className="leading-relaxed" {...p} />,
  a: (p) => (
    <a
      className="text-verdigris underline decoration-verdigris/30 underline-offset-2 hover:decoration-verdigris break-words"
      target="_blank"
      rel="noreferrer"
      {...p}
    />
  ),
  hr: () => <hr className="my-8 border-hairline" />,
  blockquote: (p) => (
    <blockquote className="border-l-2 border-bronze pl-4 italic text-slate my-4" {...p} />
  ),
}

export default function ManuscriptView({ paper, status }) {
  if (!paper) {
    return (
      <div className="bg-surface rounded-sm border border-hairline p-8 sm:p-10 min-h-[420px] flex flex-col items-center justify-center text-center gap-3">
        <FileText size={28} className="text-slate-light" strokeWidth={1.5} />
        <p className="font-display italic text-slate text-[15px]">
          {status === 'error' ? 'The manuscript could not be completed.' : 'The manuscript is being prepared\u2026'}
        </p>
      </div>
    )
  }

  return (
    <article className="bg-canvas rounded-sm border border-hairline elevate p-8 sm:p-12">
      <ReactMarkdown components={mdComponents}>{paper}</ReactMarkdown>
    </article>
  )
}
