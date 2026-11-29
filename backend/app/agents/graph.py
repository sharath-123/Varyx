from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from app.agents.state import ExperimentState

from app.agents.nodes import (
    planning_node,
    approval_node,
    management_node,
    execution_node,
    analysis_node,
    decision_approval_node,
    rejected_node,
    route_approval,
    route_verification,
)


def build_experiment_graph():

    workflow = StateGraph(ExperimentState)

    workflow.add_node("planner", planning_node)
    workflow.add_node("approval", approval_node)
    workflow.add_node("management", management_node)
    workflow.add_node("execution", execution_node)
    workflow.add_node("analysis", analysis_node)

    workflow.add_node(
        "decision_approval",
        decision_approval_node,
    )

    workflow.add_node("rejected", rejected_node)

    workflow.add_edge(START, "planner")

    workflow.add_edge("planner", "approval")

    workflow.add_conditional_edges(
        "approval",
        route_approval,
        {
            "approved": "management",
            "rejected": "rejected",
        },
    )

    workflow.add_conditional_edges(
        "management",
        route_verification,
        {
            "verified": "execution",
            "failed": END,
        },
    )

    workflow.add_edge("execution", "analysis")

    workflow.add_edge(
        "analysis",
        "decision_approval",
    )

    workflow.add_edge("decision_approval", END)

    workflow.add_edge("rejected", END)

    return workflow.compile(
        checkpointer=InMemorySaver()
    )


experiment_graph = build_experiment_graph()