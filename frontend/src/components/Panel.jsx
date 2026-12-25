import { X } from 'lucide-react'

export default function Panel({ title, icon, open, onClose, children }) {
  return (
    <>
      <div
        className={`fixed inset-0 bg-ink/20 backdrop-blur-[2px] z-40 transition-opacity duration-300
          ${open ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'}`}
        onClick={onClose}
      />
      <aside
        className={`fixed top-0 right-0 h-full w-full sm:w-[420px] bg-canvas z-50 elevate-lg
          border-l border-hairline
          flex flex-col transition-transform duration-300 ease-out
          ${open ? 'translate-x-0' : 'translate-x-full'}`}
        aria-hidden={!open}
      >
        <div className="flex items-center justify-between px-6 py-5 border-b border-hairline">
          <div className="flex items-center gap-2.5">
            {icon}
            <h2 className="font-display text-lg text-ink">{title}</h2>
          </div>
          <button
            onClick={onClose}
            aria-label="Close panel"
            className="text-slate hover:text-ink transition-colors p-1"
          >
            <X size={18} />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto scrollbar-thin">{children}</div>
      </aside>
    </>
  )
}
