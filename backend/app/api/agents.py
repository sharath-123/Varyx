from fastapi import APIRouter, HTTPException

from app.schemas.workflow import (
    CreateWorkflowRequest,
    ApproveWorkflowRequest,
    ApproveDecisionRequest,
    WorkflowResponse,
)

from app.services.workflow_service import (
    workflow_service,
    WorkflowNotFoundError,
    WorkflowConflictError,
)


router = APIRouter(
    prefix="/agents",
    tags=["Agentic Experiments"],
)


@router.post("/plan", response_model=WorkflowResponse)
def create_plan(request: CreateWorkflowRequest):

    try:
        return workflow_service.create(
            objective=request.objective
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Experiment planning failed.",
        ) from exc


@router.get("/{thread_id}", response_model=WorkflowResponse)
def get_workflow(thread_id: str):

    try:
        return workflow_service.get(thread_id)

    except WorkflowNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post(
    "/{thread_id}/approve",
    response_model=WorkflowResponse,
)
def approve_workflow(
    thread_id: str,
    request: ApproveWorkflowRequest,
):

    try:
        return workflow_service.approve(
            thread_id=thread_id,
            approved=request.approved,
            execution_budget=request.execution_budget,
            configuration_verified=request.configuration_verified,
        )

    except WorkflowNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except WorkflowConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Experiment execution failed.",
        ) from exc


@router.post(
    "/{thread_id}/decision",
    response_model=WorkflowResponse,
)
def approve_decision(
    thread_id: str,
    request: ApproveDecisionRequest,
):

    try:
        return workflow_service.approve_decision(
            thread_id=thread_id,
            approved=request.approved,
        )

    except WorkflowNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except WorkflowConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc