import {
  Check,
  X,
  LoaderCircle,
  Info,
} from 'lucide-react'

import type {
  ExperimentDecision,
} from '../types/experiment'

interface Props {
  decision: ExperimentDecision
  awaitingApproval: boolean
  approved: boolean | null
  loading: boolean
  onDecision: (approved: boolean) => void
}

const recommendationLabels = {
  continue_experiment: 'Continue experiment',
  retain_control: 'Retain control',
  rollout_treatment: 'Consider treatment rollout',
}

export default function RecommendationPanel({
  decision,
  awaitingApproval,
  approved,
  loading,
  onDecision,
}: Props) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white">

      <div className="border-b border-slate-200 p-5">

        <p className="text-xs font-medium text-slate-500">
          AI RECOMMENDATION
        </p>

        <h2 className="mt-2 text-xl font-semibold">
          {recommendationLabels[decision.recommendation]}
        </h2>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          {decision.summary}
        </p>

        <p className="mt-3 text-xs text-slate-500">
          Agent confidence:{' '}
          <span className="font-medium capitalize text-slate-700">
            {decision.confidence}
          </span>
        </p>

      </div>

      <div className="space-y-6 p-5">

        {[
          {
            title: 'Key findings',
            items: decision.findings,
          },
          {
            title: 'Risks and limitations',
            items: decision.risks,
          },
          {
            title: 'Recommended next steps',
            items: decision.next_actions,
          },
        ].map((section) => (
          <div key={section.title}>

            <h3 className="text-sm font-semibold">
              {section.title}
            </h3>

            <ul className="mt-3 list-disc space-y-2 pl-4 text-sm leading-6 text-slate-600">
              {section.items.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>

          </div>
        ))}

        <div className="flex items-start gap-2 rounded-md bg-slate-50 p-3 text-xs leading-5 text-slate-600">

          <Info size={16} className="mt-0.5 shrink-0" />

          Accepting this recommendation records human
          approval. It does not modify Flagsmith flags
          or automatically roll out a treatment.

        </div>

      </div>

      {awaitingApproval && (
        <div className="flex flex-wrap justify-end gap-3 border-t border-slate-200 p-5">

          <button
            disabled={loading}
            onClick={() => onDecision(false)}
            className="flex items-center gap-2 rounded-md border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50"
          >
            <X size={16} />
            Reject
          </button>

          <button
            disabled={loading}
            onClick={() => onDecision(true)}
            className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            {loading ? (
              <LoaderCircle size={16} className="animate-spin" />
            ) : (
              <Check size={16} />
            )}

            Accept recommendation
          </button>

        </div>
      )}

      {approved !== null && (
        <div className="border-t border-slate-200 p-5">

          <p className={`flex items-center gap-2 text-sm font-medium ${
            approved ? 'text-green-700' : 'text-slate-600'
          }`}>
            {approved ? <Check size={16} /> : <X size={16} />}

            {approved
              ? 'Recommendation accepted'
              : 'Recommendation rejected'}
          </p>

        </div>
      )}

    </section>
  )
}