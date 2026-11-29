export interface ExperimentVariant {
  name: string
  value: 'basic' | 'structured'
  description: string
  weight: number
}

export interface ExperimentMetric {
  name: string
  event_name: string
  aggregation: 'mean' | 'occurrence'
  direction: 'increase' | 'decrease'
}

export interface SuccessCriteria {
  minimum_token_reduction_percent: number
  minimum_latency_reduction_percent: number
  maximum_accuracy_drop_percentage_points: number
}

export interface ExperimentPlan {
  name: string
  objective: string
  hypothesis: string
  feature_name: string
  control: ExperimentVariant
  treatment: ExperimentVariant
  primary_metric: ExperimentMetric
  secondary_metrics: ExperimentMetric[]
  success_criteria: SuccessCriteria
  sample_size: number
  participation_percent: number
  rationale: string
}

export interface ExperimentVerification {
  feature_name: string
  feature_id: number
  experiment_id: string
  verified: boolean
  checked_identities: number
  enrolled_identities: number
  observed_strategies: Record<string, number>
  checks: string[]
  warnings: string[]
}

export interface VariantMetrics {
  variant: string
  samples: number
  passed: number
  failed: number
  accuracy: number
  average_latency_ms: number
  average_tokens: number | null
  models: Record<string, number>
}

export interface ExperimentSummary {
  run_id: string
  total_evaluations: number
  successful_evaluations: number
  execution_errors: number
  overall_accuracy: number | null
  variants: VariantMetrics[]
}

export interface ExperimentDecision {
  recommendation:
    | 'rollout_treatment'
    | 'retain_control'
    | 'continue_experiment'

  confidence: 'low' | 'medium' | 'high'
  summary: string
  findings: string[]
  risks: string[]
  next_actions: string[]
  requires_human_approval: boolean
}

export interface WorkflowResponse {
  thread_id: string
  status: string
  plan: ExperimentPlan | null
  verification: ExperimentVerification | null
  summary: ExperimentSummary | null
  decision: ExperimentDecision | null
  approved: boolean | null
  decision_approved: boolean | null
  error: string | null
}