export default function Header() {
  return (
    <header className="flex items-center justify-between px-6 sm:px-10 py-5 border-b border-hairline">
      <div className="flex items-center gap-3">
        <span className="w-7 h-7 rounded-md bg-ink text-canvas font-display text-[15px] flex items-center justify-center">
          I
        </span>
        <div className="flex items-baseline gap-2.5">
          <span className="font-display text-xl tracking-tight text-ink">Inquiry</span>
          <span className="hidden sm:inline font-mono text-[11px] uppercase tracking-[0.18em] text-slate">
            autonomous research
          </span>
        </div>
      </div>
      <div className="flex items-center gap-1.5 font-mono text-[11px] text-slate">
        <span className="w-1.5 h-1.5 rounded-full bg-verdigris" />
        <span className="hidden sm:inline">agents online</span>
      </div>
    </header>
  )
}
