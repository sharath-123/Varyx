import { useState } from 'react'
import axios from 'axios'

import { experimentApi } from '../api/experiment'
import type { WorkflowResponse } from '../types/experiment'

type LoadingAction =
  | 'planning'
  | 'executing'
  | 'deciding'
  | 'loading'
  | null

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (error.code === 'ECONNABORTED') {
      return 'Request timed out. Check the existing workflow before retrying.'
    }

    return error.message
  }

  return error instanceof Error
    ? error.message
    : 'An unexpected error occurred.'
}

export function useExperiment() {
  const [workflow, setWorkflow] =
    useState<WorkflowResponse | null>(null)

  const [loading, setLoading] =
    useState<LoadingAction>(null)

  const [error, setError] =
    useState<string | null>(null)

  async function execute(
    action: LoadingAction,
    request: () => Promise<WorkflowResponse>
  ) {
    setLoading(action)
    setError(null)

    try {
      const result = await request()

      setWorkflow(result)

      if (result.error) {
        setError(result.error)
      }

      return result
    } catch (err) {
      setError(getErrorMessage(err))
      return null
    } finally {
      setLoading(null)
    }
  }

  async function generatePlan(objective: string) {
    return execute('planning', () =>
      experimentApi.createPlan(objective.trim())
    )
  }

  async function approvePlan(
    approved: boolean,
    executionBudget: number,
    configurationVerified: boolean
  ) {
    if (!workflow) return null

    return execute('executing', () =>
      experimentApi.approvePlan(
        workflow.thread_id,
        approved,
        executionBudget,
        configurationVerified
      )
    )
  }

  async function approveDecision(approved: boolean) {
    if (!workflow) return null

    return execute('deciding', () =>
      experimentApi.approveDecision(
        workflow.thread_id,
        approved
      )
    )
  }

  async function loadWorkflow(threadId: string) {
    return execute('loading', () =>
      experimentApi.getWorkflow(threadId)
    )
  }

  function reset() {
    setWorkflow(null)
    setError(null)
  }

  return {
    workflow,
    loading,
    error,
    generatePlan,
    approvePlan,
    approveDecision,
    loadWorkflow,
    reset,
    isLoading: loading !== null,
  }
}