import { useState } from 'react'

import {
  AlertCircle,
  FlaskConical,
  LoaderCircle,
  Plus,
  RefreshCw,
} from 'lucide-react'

import { useExperiment } from '../hooks/useExperiment'

import Sidebar from '../components/Sidebar'
import ObjectiveForm from '../components/ObjectiveForm'
import ExperimentPlan from '../components/ExperimentPlan'
import VerificationPanel from '../components/VerificationPanel'
import MetricsOverview from '../components/MetricsOverview'
import VariantComparison from '../components/VariantComparison'
import RecommendationPanel from '../components/RecommendationPanel'

const statusLabels: Record<string, string> = {
  awaiting_approval: 'Awaiting approval',
  approved: 'Approved',
  configuration_verified: 'Configuration verified',
  configuration_verification_failed: 'Verification failed',
  execution_completed: 'Execution completed',
  awaiting_decision_approval: 'Awaiting decision approval',
  recommendation_accepted: 'Recommendation accepted',
  recommendation_rejected: 'Recommendation rejected',
  experiment_rejected: 'Experiment rejected',
}

export default function ExperimentWorkspace() {
  const {
    workflow,
    loading,
    error,
    generatePlan,
    approvePlan,
    approveDecision,
    loadWorkflow,
    reset,
    isLoading,
  } = useExperiment()

  const [threadId, setThreadId] = useState('')
  const [formVersion, setFormVersion] = useState(0)

  function newExperiment() {
    reset()
    setThreadId('')
    setFormVersion((previous) => previous + 1)
  }

  return (
    <div className="flex min-h-screen bg-white">

      <Sidebar
        onNewExperiment={newExperiment}
        disabled={isLoading}
      />

      <main className="min-w-0 flex-1">

        <header className="flex min-h-16 items-center justify-between gap-4 border-b border-slate-200 px-5 lg:px-8">

          <div className="flex items-center gap-2 text-sm">
            <span className="text-slate-500">
              Experiments
            </span>

            <span className="text-slate-300">/</span>

            <span className="font-medium">
              {workflow ? 'Workspace' : 'New experiment'}
            </span>
          </div>

          <button
            onClick={newExperiment}
            disabled={isLoading}
            className="flex items-center gap-2 rounded-md border border-slate-200 px-3 py-2 text-xs hover:bg-slate-50"
          >
            <Plus size={15} />
            New experiment
          </button>

        </header>

        <div className="mx-auto max-w-7xl space-y-6 px-5 py-8 lg:px-8">

          <div className="flex flex-wrap items-start justify-between gap-4">

            <div>
              <p className="text-xs text-slate-500">
                {workflow?.verification
                  ? `Experiment #${workflow.verification.experiment_id}`
                  : 'Experiment workspace'}
              </p>

              <h1 className="mt-2 text-2xl font-semibold tracking-tight">
                {workflow?.plan?.name ?? 'Create experiment'}
              </h1>

              <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-500">
                {workflow?.plan?.objective ??
                  'Define an objective, evaluate prompt strategies and make evidence-based decisions.'}
              </p>
            </div>

            {workflow && (
              <span className="rounded-md border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-600">
                {statusLabels[workflow.status] ?? workflow.status}
              </span>
            )}

          </div>

          {workflow && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">

              <p className="break-all font-mono text-xs text-slate-500">
                Workflow: {workflow.thread_id}
              </p>

              <button
                disabled={isLoading}
                onClick={() => loadWorkflow(workflow.thread_id)}
                className="flex items-center gap-2 text-xs text-blue-600 hover:text-blue-800"
              >
                <RefreshCw size={14} />
                Refresh
              </button>

            </div>
          )}

          {error && (
            <div
              role="alert"
              className="flex items-start gap-3 rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-700"
            >
              <AlertCircle size={18} className="shrink-0" />
              {error}
            </div>
          )}

          {!workflow && (
            <>
              <ObjectiveForm
                key={formVersion}
                onSubmit={generatePlan}
                loading={loading === 'planning'}
                disabled={isLoading}
              />

              <details className="rounded-lg border border-slate-200 p-4">

                <summary className="cursor-pointer text-sm text-slate-600">
                  Open an existing workflow
                </summary>

                <form
                  onSubmit={(event) => {
                    event.preventDefault()

                    if (threadId.trim()) {
                      loadWorkflow(threadId.trim())
                    }
                  }}
                  className="mt-4 flex flex-wrap gap-3"
                >
                  <input
                    value={threadId}
                    onChange={(event) =>
                      setThreadId(event.target.value)
                    }
                    placeholder="Workflow thread ID"
                    disabled={isLoading}
                    className="min-w-0 flex-1 rounded-md border border-slate-300 px-3 py-2 text-sm"
                  />

                  <button
                    disabled={isLoading || !threadId.trim()}
                    className="rounded-md border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50"
                  >
                    Open workflow
                  </button>
                </form>

              </details>

              {!isLoading && (
                <div className="flex flex-col items-center py-16 text-center">

                  <FlaskConical
                    size={30}
                    className="text-slate-300"
                  />

                  <p className="mt-4 text-sm font-medium text-slate-600">
                    No experiment yet
                  </p>

                  <p className="mt-2 text-sm text-slate-400">
                    Generate a plan to get started.
                  </p>

                </div>
              )}
            </>
          )}

          {loading === 'executing' && (
            <div
              role="status"
              className="flex items-start gap-3 rounded-md border border-blue-200 bg-blue-50 p-4"
            >

              <LoaderCircle
                size={20}
                className="mt-0.5 shrink-0 animate-spin text-blue-600"
              />

              <div>
                <p className="text-sm font-medium text-blue-800">
                  Processing experiment
                </p>

                <p className="mt-1 text-xs leading-5 text-blue-700">
                  The backend is processing your approval.
                  Approved experiments undergo Flagsmith
                  verification, live evaluation and analysis.
                  This may take several minutes.
                </p>
              </div>

            </div>
          )}

          {workflow?.summary && (
            <MetricsOverview summary={workflow.summary} />
          )}

          {workflow && (
            <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_340px]">

              <div className="min-w-0 space-y-6">

                {workflow.summary && (
                  <VariantComparison
                    summary={workflow.summary}
                    plan={workflow.plan}
                  />
                )}

                {workflow.plan && (
                  <ExperimentPlan
                    key={workflow.thread_id}
                    plan={workflow.plan}
                    awaitingApproval={
                      workflow.status === 'awaiting_approval'
                    }
                    loading={isLoading}
                    onApprove={approvePlan}
                  />
                )}

              </div>

              <div className="min-w-0 space-y-6">

                {workflow.decision && (
                  <RecommendationPanel
                    decision={workflow.decision}
                    awaitingApproval={
                      workflow.status === 'awaiting_decision_approval'
                    }
                    approved={workflow.decision_approved}
                    loading={isLoading}
                    onDecision={approveDecision}
                  />
                )}

                {workflow.verification && (
                  <VerificationPanel
                    verification={workflow.verification}
                  />
                )}

              </div>

            </div>
          )}

        </div>

      </main>

    </div>
  )
}