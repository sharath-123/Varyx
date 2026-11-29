from langgraph.types import interrupt

from app.agents.state import ExperimentState
from app.agents.planner import ExperimentPlanner
from app.agents.decision_agent import DecisionAgent

from app.schemas.agent import ExperimentPlan

from app.services.experiment_executor import ExperimentExecutor
from app.services.analysis_payload import build_analysis_payload
from app.services.flagsmith_management import (
    FlagsmithManagementService,
)


def planning_node(state: ExperimentState) -> dict:

    planner = ExperimentPlanner()
    plan = planner.generate_plan(state["objective"])

    return {
        "plan": plan.model_dump(mode="json"),
        "status": "awaiting_approval",
        "error": None,
    }


def approval_node(state: ExperimentState) -> dict:

    plan = state.get("plan")
    if plan is None:
        raise ValueError("Experiment plan is required for approval.")

    decision = interrupt({
        "type": "experiment_approval",
        "message": "Review the experiment plan and execution budget.",
        "plan": plan,
        "minimum_budget": 10,
        "maximum_budget": 100,
        "default_budget": 30,
        "execution_mode": "existing_flagsmith_experiment",
    })

    if not isinstance(decision, dict):
        raise ValueError("Invalid approval response.")

    approved = decision.get("approved")

    if not isinstance(approved, bool):
        raise ValueError("Approval must be a boolean.")

    if not approved:
        return {
            "approved": False,
            "status": "rejected",
        }

    budget = decision.get("execution_budget")

    if type(budget) is not int or not 10 <= budget <= 100:
        raise ValueError("Execution budget must be between 10 and 100.")

    if decision.get("configuration_verified") is not True:
        raise ValueError(
            "Existing Flagsmith configuration must be verified."
        )

    return {
        "approved": True,
        "execution_budget": budget,
        "status": "approved",
    }


def execution_node(state: ExperimentState) -> dict:

    if state.get("approved") is not True:
        raise ValueError("Experiment execution requires approval.")

    execution_budget = state.get("execution_budget")
    if type(execution_budget) is not int or not 10 <= execution_budget <= 100:
        raise ValueError("A valid execution budget is required.")

    if state.get("configuration_verified") is not True:
        raise ValueError(
            "Experiment configuration has not been verified."
        )
    
    executor = ExperimentExecutor()

    results = executor.execute(
        sample_size=execution_budget,
        live=True,
    )

    return {
        "experiment_results": results,
        "status": "execution_completed",
    }


def analysis_node(state: ExperimentState) -> dict:

    data = state.get("experiment_results")
    if data is None:
        raise ValueError("Experiment results are required for analysis.")

    payload = build_analysis_payload(data)

    plan_data = state.get("plan")
    if plan_data is None:
        raise ValueError("Experiment plan is required for analysis.")

    plan = ExperimentPlan.model_validate(plan_data)

    agent = DecisionAgent()

    decision = agent.analyze(
        experiment_data=payload,
        plan=plan,
    )

    return {
        "decision": decision.model_dump(mode="json"),
        "status": "awaiting_decision_approval",
    }


def decision_approval_node(state: ExperimentState) -> dict:

    experiment_results = state.get("experiment_results")
    if experiment_results is None:
        raise ValueError("Experiment results are required for decision approval.")

    decision = state.get("decision")
    if decision is None:
        raise ValueError("Decision is required for decision approval.")

    response = interrupt({
        "type": "decision_approval",
        "message": "Review the AI recommendation.",
        "decision": decision,
        "summary": experiment_results["summary"],
    })

    if not isinstance(response, dict):
        raise ValueError("Invalid decision response.")

    approved = response.get("approved")

    if not isinstance(approved, bool):
        raise ValueError("Approval must be a boolean.")

    return {
        "decision_approved": approved,
        "status": (
            "recommendation_accepted"
            if approved
            else "recommendation_rejected"
        ),
    }


def rejected_node(state: ExperimentState) -> dict:

    return {
        "status": "experiment_rejected",
    }


def route_approval(state: ExperimentState) -> str:

    return (
        "approved"
        if state.get("approved") is True
        else "rejected"
    )

def management_node(state: ExperimentState) -> dict:

    if state.get("approved") is not True:
        raise ValueError(
            "Management verification requires approval."
        )

    print("\n--- Flagsmith Management Verification ---")

    try:

        plan_data = state.get("plan")
        if plan_data is None:
            raise ValueError("Experiment plan is required for verification.")

        plan = ExperimentPlan.model_validate(plan_data)

        management = FlagsmithManagementService()

        verification = management.verify_experiment(
            plan=plan,
            sample_size=20,
        )

        print(
            f"Experiment ID: {verification.experiment_id}"
        )

        print(
            f"Observed strategies: "
            f"{verification.observed_strategies}"
        )

        print("Runtime configuration verified.")

        return {
            "verification": verification.model_dump(
                mode="json"
            ),
            "configuration_verified": verification.verified,
            "status": "configuration_verified",
            "error": None,
        }

    except Exception as exc:

        print(f"Verification failed: {exc}")

        return {
            "configuration_verified": False,
            "status": "configuration_verification_failed",
            "error": str(exc),
        }


def route_verification(state: ExperimentState) -> str:

    if state.get("configuration_verified") is True:
        return "verified"

    return "failed"