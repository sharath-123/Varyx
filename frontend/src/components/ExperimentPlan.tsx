import { useState } from 'react'
import { Check, X, LoaderCircle } from 'lucide-react'

import type {
  ExperimentPlan as Plan,
} from '../types/experiment'

interface Props {
  plan: Plan
  awaitingApproval: boolean
  loading: boolean
  onApprove: (
    approved: boolean,
    budget: number,
    verified: boolean
  ) => void
}

export default function ExperimentPlan({
  plan,
  awaitingApproval,
  loading,
  onApprove,
}: Props) {
  const [budget, setBudget] = useState(10)
  const [verified, setVerified] = useState(false)

  return (
    <section className="rounded-lg border border-slate-200 bg-white">

      <div className="border-b border-slate-200 p-5">
        <p className="text-xs font-medium text-slate-500">
          EXPERIMENT PLAN
        </p>

        <h2 className="mt-2 text-lg font-semibold">
          {plan.name}
        </h2>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          {plan.hypothesis}
        </p>
      </div>

      <div className="space-y-6 p-5">

        <div className="grid gap-4 sm:grid-cols-2">

          {[plan.control, plan.treatment].map(
            (variant, index) => (
              <div
                key={variant.value}
                className="rounded-md border border-slate-200 p-4"
              >
                <div className="flex justify-between">
                  <span className="text-xs text-slate-500">
                    {index === 0 ? 'Control' : 'Treatment'}
                  </span>

                  <span className="text-sm font-medium">
                    {variant.weight}%
                  </span>
                </div>

                <h3 className="mt-2 font-medium capitalize">
                  {variant.value}
                </h3>

                <p className="mt-1 text-sm text-slate-600">
                  {variant.description}
                </p>
              </div>
            )
          )}

        </div>

        <div>
          <h3 className="mb-3 text-sm font-semibold">
            Experiment metrics
          </h3>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-slate-500">
                <tr>
                  <th className="py-3 font-medium">Metric</th>
                  <th className="font-medium">Aggregation</th>
                  <th className="font-medium">Direction</th>
                </tr>
              </thead>

              <tbody>
                {[
                  plan.primary_metric,
                  ...plan.secondary_metrics,
                ].map((metric, index) => (
                  <tr
                    key={metric.event_name}
                    className="border-b border-slate-100"
                  >
                    <td className="py-3">
                      {metric.name}

                      {index === 0 && (
                        <span className="ml-2 text-xs text-blue-600">
                          Primary
                        </span>
                      )}
                    </td>

                    <td className="capitalize">
                      {metric.aggregation}
                    </td>

                    <td className="capitalize">
                      {metric.direction}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div>
          <h3 className="mb-3 text-sm font-semibold">
            Success criteria
          </h3>

          <dl className="space-y-3 text-sm">

            <div className="flex justify-between gap-4">
              <dt className="text-slate-600">
                Minimum token reduction
              </dt>
              <dd className="font-medium">
                {plan.success_criteria.minimum_token_reduction_percent}%
              </dd>
            </div>

            <div className="flex justify-between gap-4">
              <dt className="text-slate-600">
                Minimum latency reduction
              </dt>
              <dd className="font-medium">
                {plan.success_criteria.minimum_latency_reduction_percent}%
              </dd>
            </div>

            <div className="flex justify-between gap-4">
              <dt className="text-slate-600">
                Maximum accuracy drop
              </dt>
              <dd className="font-medium">
                {plan.success_criteria.maximum_accuracy_drop_percentage_points} pp
              </dd>
            </div>

            <div className="flex justify-between gap-4">
              <dt className="text-slate-600">
                Proposed sample size
              </dt>
              <dd className="font-medium">
                {plan.sample_size}
              </dd>
            </div>

          </dl>
        </div>

        <div>
          <h3 className="text-sm font-semibold">
            Planning rationale
          </h3>

          <p className="mt-2 text-sm leading-6 text-slate-600">
            {plan.rationale}
          </p>
        </div>

      </div>

      {awaitingApproval && (
        <div className="space-y-4 border-t border-slate-200 bg-slate-50 p-5">

          <h3 className="text-sm font-semibold">
            Approve experiment
          </h3>

          <label
            htmlFor="budget"
            className="block text-sm text-slate-600"
          >
            Execution budget
          </label>

          <select
            id="budget"
            value={budget}
            disabled={loading}
            onChange={(event) =>
              setBudget(Number(event.target.value))
            }
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            {[10, 20, 30, 50, 100].map((value) => (
              <option key={value} value={value}>
                {value} evaluations
              </option>
            ))}
          </select>

          {budget < plan.sample_size && (
            <p className="text-xs text-slate-500">
              This execution budget is smaller than the
              proposed sample size. Results are exploratory.
            </p>
          )}

          <label className="flex items-start gap-3 text-sm text-slate-600">

            <input
              type="checkbox"
              checked={verified}
              disabled={loading}
              onChange={(event) =>
                setVerified(event.target.checked)
              }
              className="mt-1 accent-blue-600"
            />

            <span>
              I have confirmed the traffic allocation,
              participation and metrics in Flagsmith.
            </span>

          </label>

          <div className="flex flex-wrap justify-end gap-3">

            <button
              disabled={loading}
              onClick={() =>
                onApprove(false, budget, false)
              }
              className="flex items-center gap-2 rounded-md border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-100"
            >
              <X size={16} />
              Reject
            </button>

            <button
              disabled={loading || !verified}
              onClick={() =>
                onApprove(true, budget, verified)
              }
              className="flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
            >
              {loading ? (
                <LoaderCircle
                  size={16}
                  className="animate-spin"
                />
              ) : (
                <Check size={16} />
              )}

              {loading
                ? 'Processing...'
                : 'Approve and run'}
            </button>

          </div>
        </div>
      )}

    </section>
  )
}