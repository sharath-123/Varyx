import { ShieldCheck, Check, Info } from 'lucide-react'

import type {
  ExperimentVerification,
} from '../types/experiment'

interface Props {
  verification: ExperimentVerification
}

export default function VerificationPanel({
  verification,
}: Props) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5">

      <div className="flex items-center gap-2">
        <ShieldCheck
          size={20}
          className="text-green-600"
        />

        <h2 className="font-semibold">
          Flagsmith verification
        </h2>
      </div>

      <p className="mt-2 text-sm text-slate-500">
        Experiment #{verification.experiment_id}
        {' · '}
        {verification.feature_name}
      </p>

      <div className="my-5 grid grid-cols-2 gap-4">

        <div>
          <p className="text-xs text-slate-500">
            Identities checked
          </p>

          <p className="mt-1 text-2xl font-semibold">
            {verification.checked_identities}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">
            Enrolled identities
          </p>

          <p className="mt-1 text-2xl font-semibold">
            {verification.enrolled_identities}
            <span className="text-sm font-normal text-slate-500">
              /{verification.checked_identities}
            </span>
          </p>
        </div>

      </div>

      <div className="space-y-3 border-t border-slate-100 pt-4">

        {verification.checks.map((check) => (
          <div
            key={check}
            className="flex items-start gap-2 text-sm text-slate-600"
          >
            <Check
              size={16}
              className="mt-0.5 shrink-0 text-green-600"
            />

            {check}
          </div>
        ))}

      </div>

      <div className="mt-5 space-y-2 border-t border-slate-200 pt-4">

        <h3 className="flex items-center gap-2 text-xs font-medium text-slate-500">
          <Info size={14} />
          Verification limitations
        </h3>

        {verification.warnings.map((warning) => (
          <p
            key={warning}
            className="text-xs leading-5 text-slate-500"
          >
            {warning}
          </p>
        ))}

      </div>

    </section>
  )
}