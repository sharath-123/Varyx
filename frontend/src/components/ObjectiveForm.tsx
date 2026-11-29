import { useState } from 'react'
import { ArrowRight, LoaderCircle } from 'lucide-react'

interface ObjectiveFormProps {
  onSubmit: (objective: string) => void
  loading: boolean
  disabled: boolean
}

export default function ObjectiveForm({
  onSubmit,
  loading,
  disabled,
}: ObjectiveFormProps) {
  const [objective, setObjective] = useState('')

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault()

        if (objective.trim().length >= 10) {
          onSubmit(objective.trim())
        }
      }}
      className="rounded-lg border border-slate-200 bg-white p-5"
    >
      <label
        htmlFor="objective"
        className="text-sm font-medium text-slate-900"
      >
        Experiment objective
      </label>

      <textarea
        id="objective"
        value={objective}
        onChange={(event) =>
          setObjective(event.target.value)
        }
        placeholder="Reduce LLM token consumption by 20% without compromising answer correctness."
        disabled={disabled}
        maxLength={2000}
        rows={3}
        className="mt-3 w-full resize-y rounded-md border border-slate-300 px-3 py-3 text-sm leading-6 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
      />

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">

        <span className="text-xs text-slate-500">
          {objective.length} / 2000 characters
        </span>

        <button
          type="submit"
          disabled={
            disabled || objective.trim().length < 10
          }
          className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          {loading ? (
            <>
              <LoaderCircle
                size={16}
                className="animate-spin"
              />
              Generating plan...
            </>
          ) : (
            <>
              Generate plan
              <ArrowRight size={16} />
            </>
          )}
        </button>

      </div>
    </form>
  )
}