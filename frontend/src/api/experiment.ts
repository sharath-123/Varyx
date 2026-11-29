import { apiClient } from './client'
import type { WorkflowResponse } from '../types/experiment'

export const experimentApi = {
  async createPlan(objective: string): Promise<WorkflowResponse> {
    const { data } = await apiClient.post('/agents/plan', {
      objective,
    })
    return data
  },

  async getWorkflow(threadId: string): Promise<WorkflowResponse> {
    const { data } = await apiClient.get(`/agents/${threadId}`)
    return data
  },

  async approvePlan(
    threadId: string,
    approved: boolean,
    executionBudget: number,
    configurationVerified: boolean
  ): Promise<WorkflowResponse> {
    const { data } = await apiClient.post(
      `/agents/${threadId}/approve`,
      {
        approved,
        execution_budget: executionBudget,
        configuration_verified: configurationVerified,
      }
    )
    return data
  },

  async approveDecision(
    threadId: string,
    approved: boolean
  ): Promise<WorkflowResponse> {
    const { data } = await apiClient.post(
      `/agents/${threadId}/decision`,
      { approved }
    )
    return data
  },
}