import type {
  ExperimentSummary,
  ExperimentPlan,
} from '../types/experiment'

interface Props {
  summary: ExperimentSummary
  plan: ExperimentPlan | null
}

function reduction(
  control: number | null | undefined,
  treatment: number | null | undefined
) {
  if (
    control == null ||
    treatment == null ||
    control <= 0
  ) {
    return null
  }

  return ((control - treatment) / control) * 100
}

export default function VariantComparison({
  summary,
  plan,
}: Props) {
  const basic = summary.variants.find(
    (v) => v.variant === 'basic'
  )

  const structured = summary.variants.find(
    (v) => v.variant === 'structured'
  )

  const maxTokens = Math.max(
    1,
    ...summary.variants.map((v) => v.average_tokens ?? 0)
  )

  const tokenReduction = reduction(
    basic?.average_tokens,
    structured?.average_tokens
  )

  const latencyReduction = reduction(
    basic?.average_latency_ms,
    structured?.average_latency_ms
  )

  const accuracyDrop =
    basic && structured
      ? basic.accuracy - structured.accuracy
      : null

  const criteria = plan
    ? [
        {
          label: 'Token reduction',
          actual: tokenReduction,
          target:
            plan.success_criteria.minimum_token_reduction_percent,
          unit: '%',
          maximum: false,
        },
        {
          label: 'Latency reduction',
          actual: latencyReduction,
          target:
            plan.success_criteria.minimum_latency_reduction_percent,
          unit: '%',
          maximum: false,
        },
        {
          label: 'Accuracy drop',
          actual: accuracyDrop,
          target:
            plan.success_criteria.maximum_accuracy_drop_percentage_points,
          unit: ' pp',
          maximum: true,
        },
      ]
    : []

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5">

      <h2 className="font-semibold">
        Variant performance
      </h2>

      <p className="mt-1 text-sm text-slate-500">
        Average token consumption per completed evaluation
      </p>

      <div className="my-6 space-y-5">
        {summary.variants.map((variant) => (
          <div key={variant.variant}>

            <div className="mb-2 flex justify-between text-sm">
              <span className="capitalize text-slate-600">
                {variant.variant}
              </span>

              <span className="font-medium">
                {variant.average_tokens?.toFixed(2) ?? 'N/A'}
              </span>
            </div>

            <div className="h-7 overflow-hidden rounded bg-slate-100">
              <div
                className={`h-full rounded ${
                  variant.variant === 'structured'
                    ? 'bg-blue-600'
                    : 'bg-slate-400'
                }`}
                style={{
                  width: `${
                    ((variant.average_tokens ?? 0) / maxTokens) * 100
                  }%`,
                }}
              />
            </div>

          </div>
        ))}
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">

          <thead className="border-b border-slate-200 text-slate-500">
            <tr>
              <th className="py-3 font-medium">Variant</th>
              <th className="font-medium">Samples</th>
              <th className="font-medium">Accuracy</th>
              <th className="font-medium">Avg. tokens</th>
              <th className="font-medium">Avg. latency</th>
            </tr>
          </thead>

          <tbody>
            {summary.variants.map((variant) => (
              <tr
                key={variant.variant}
                className="border-b border-slate-100"
              >
                <td className="py-4 capitalize font-medium">
                  {variant.variant}
                </td>

                <td>{variant.samples}</td>

                <td>{variant.accuracy.toFixed(1)}%</td>

                <td>
                  {variant.average_tokens?.toFixed(2) ?? 'N/A'}
                </td>

                <td>
                  {variant.average_latency_ms.toFixed(2)} ms
                </td>
              </tr>
            ))}
          </tbody>

        </table>
      </div>

      {criteria.length > 0 && (
        <div className="mt-6">
          <h3 className="mb-3 text-sm font-semibold">
            Success criteria
          </h3>

          <div className="divide-y divide-slate-100">

            {criteria.map((criterion) => {
              const met =
                criterion.actual === null
                  ? null
                  : criterion.maximum
                    ? criterion.actual <= criterion.target
                    : criterion.actual >= criterion.target

              return (
                <div
                  key={criterion.label}
                  className="flex flex-wrap items-center justify-between gap-2 py-3 text-sm"
                >
                  <div>
                    <p>{criterion.label}</p>

                    <p className="mt-1 text-xs text-slate-500">
                      Target: {criterion.maximum ? '≤' : '≥'}{' '}
                      {criterion.target}{criterion.unit}
                    </p>
                  </div>

                  <div className="text-right">
                    <p className="font-medium">
                      {criterion.actual === null
                        ? 'N/A'
                        : `${criterion.actual.toFixed(2)}${criterion.unit}`}
                    </p>

                    <p className={`text-xs ${
                      met === null
                        ? 'text-slate-500'
                        : met
                          ? 'text-green-700'
                          : 'text-red-600'
                    }`}>
                      {met === null
                        ? 'Insufficient data'
                        : met
                          ? 'Target met'
                          : 'Target not met'}
                    </p>
                  </div>
                </div>
              )
            })}

          </div>

          <p className="mt-3 text-xs text-slate-500">
            Descriptive comparisons only. Meeting a target
            does not establish statistical significance.
          </p>
        </div>
      )}

      <div className="mt-6 border-t border-slate-200 pt-5">

        <h3 className="text-sm font-semibold">
          Model distribution
        </h3>

        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {summary.variants.map((variant) => (
            <div key={variant.variant}>

              <p className="mb-3 text-sm font-medium capitalize">
                {variant.variant}
              </p>

              {Object.entries(variant.models).map(
                ([model, count]) => (
                  <div
                    key={model}
                    className="flex justify-between gap-2 py-1.5 text-xs text-slate-600"
                  >
                    <span className="break-all">{model}</span>
                    <span>{count}</span>
                  </div>
                )
              )}

            </div>
          ))}
        </div>

      </div>

    </section>
  )
}