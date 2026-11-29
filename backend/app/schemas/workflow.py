from typing import Any

from pydantic import BaseModel, Field


class CreateWorkflowRequest(BaseModel):

    objective: str = Field(
        min_length=10,
        max_length=2000,
    )


class ApproveWorkflowRequest(BaseModel):

    approved: bool

    execution_budget: int = Field(
        default=10,
        ge=10,
        le=100,
    )

    configuration_verified: bool = False


class ApproveDecisionRequest(BaseModel):

    approved: bool


class WorkflowResponse(BaseModel):

    thread_id: str

    status: str

    plan: dict[str, Any] | None = None

    verification: dict[str, Any] | None = None

    summary: dict[str, Any] | None = None

    decision: dict[str, Any] | None = None

    approved: bool | None = None

    decision_approved: bool | None = None

    error: str | None = None