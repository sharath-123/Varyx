import type { ExperimentSummary } from '../types/experiment'

interface Props {
  summary: ExperimentSummary
}

export default function MetricsOverview({ summary }: Props) {
  const basic = summary.variants.find(
    (v) => v.variant === 'basic'
  )

  const structured = summary.variants.find(
    (v) => v.variant === 'structured'
  )

  const tokenSavings =
    basic?.average_tokens != null &&
    structured?.average_tokens != null &&
    basic.average_tokens > 0
      ? ((basic.average_tokens - structured.average_tokens) /
          basic.average_tokens) * 100
      : null

  const metrics = [
    {
      label: 'Evaluations',
      value: `${summary.successful_evaluations}/${summary.total_evaluations}`,
      description: `${summary.execution_errors} execution errors`,
      color: 'text-slate-900',
    },
    {
      label: 'Token savings',
      value:
        tokenSavings === null
          ? 'N/A'
          : `${tokenSavings.toFixed(1)}%`,
      description: 'Treatment vs. control',
      color:
        tokenSavings === null
          ? 'text-slate-900'
          : tokenSavings >= 0
            ? 'text-green-700'
            : 'text-red-600',
    },
    {
      label: 'Answer accuracy',
      value:
        summary.overall_accuracy == null
          ? 'N/A'
          : `${summary.overall_accuracy.toFixed(1)}%`,
      description: 'Completed evaluations only',
      color: 'text-slate-900',
    },
  ]

  return (
    <div className="grid gap-4 sm:grid-cols-3">
      {metrics.map((metric) => (
        <div
          key={metric.label}
          className="rounded-lg border border-slate-200 bg-white p-5"
        >
          <p className="text-sm text-slate-500">
            {metric.label}
          </p>

          <p className={`mt-3 text-3xl font-semibold tracking-tight ${metric.color}`}>
            {metric.value}
          </p>

          <p className="mt-2 text-xs text-slate-500">
            {metric.description}
          </p>
        </div>
      ))}
    </div>
  )
}