import {
  FlaskConical,
  Plus,
  ExternalLink,
  Code2,
} from 'lucide-react'

interface SidebarProps {
  onNewExperiment: () => void
  disabled: boolean
}

export default function Sidebar({
  onNewExperiment,
  disabled,
}: SidebarProps) {
  return (
    <aside className="hidden md:flex w-60 shrink-0 flex-col border-r border-slate-200 bg-slate-50 min-h-screen">

      <div className="px-6 py-7">
        <div className="flex items-center gap-3">

          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600 text-xl font-semibold text-white">
            V
          </div>

          <span className="text-2xl font-semibold tracking-tight">
            Varyx
          </span>

        </div>

        <p className="mt-3 text-xs text-slate-500">
          Agentic Experimentation
        </p>
      </div>

      <nav className="space-y-1 px-3">

        <div className="flex items-center gap-3 rounded-md bg-blue-50 px-3 py-3 text-sm font-medium text-blue-700">
          <FlaskConical size={18} />
          Experiments
        </div>

        <button
          disabled={disabled}
          onClick={onNewExperiment}
          className="flex w-full items-center gap-3 rounded-md px-3 py-3 text-sm text-slate-600 hover:bg-slate-100"
        >
          <Plus size={18} />
          New experiment
        </button>

      </nav>

      <div className="mt-auto space-y-1 border-t border-slate-200 p-4">

        <a
          href="https://app.flagsmith.com/"
          target="_blank"
          rel="noreferrer"
          className="flex items-center gap-3 rounded-md px-2 py-3 text-sm text-slate-600 hover:bg-slate-100"
        >
          <FlaskConical size={16} />
          Flagsmith
          <ExternalLink size={13} className="ml-auto" />
        </a>

        <a
          href="https://github.com/sharath-123/Varyx"
          target="_blank"
          rel="noreferrer"
          className="flex items-center gap-3 rounded-md px-2 py-3 text-sm text-slate-600 hover:bg-slate-100"
        >
          <Code2 size={16} />
          GitHub
          <ExternalLink size={13} className="ml-auto" />
        </a>

      </div>
    </aside>
  )
}