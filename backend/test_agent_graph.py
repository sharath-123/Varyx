import json

from uuid import uuid4

from langchain_core.runnables import RunnableConfig
from langgraph.types import Command

from app.agents.graph import experiment_graph


def ask_approval(message: str) -> bool:

    while True:

        decision = input(message).strip().lower()

        if decision in {"y", "n"}:
            return decision == "y"

        print("Please enter y or n.")


def main():

    thread_id = uuid4().hex

    config: RunnableConfig = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    objective = (
        "Reduce average LLM token consumption by "
        "at least 20 percent without compromising "
        "answer correctness."
    )

    print("--- Varyx Agentic Experimentation ---")
    print("Thread ID:", thread_id)
    print("Objective:", objective)

    # 1. Generate experiment plan

    print("\nGenerating experiment plan...")

    result = experiment_graph.invoke(
        {"objective": objective},
        config=config,
    )

    print("\nStatus:", result["status"])

    print("\n--- Proposed Experiment ---")

    print(json.dumps(result["plan"], indent=2))

    # 2. Human approval

    approved = ask_approval(
        "\nApprove experiment plan? (y/n): "
    )

    if not approved:

        result = experiment_graph.invoke(
            Command(resume={"approved": False}),
            config=config,
        )

        print("Status:", result["status"])
        return

    # 3. Confirm existing Flagsmith configuration

    verified = ask_approval(
        "Does the active Flagsmith experiment match "
        "the proposed configuration? (y/n): "
    )

    if not verified:

        result = experiment_graph.invoke(
            Command(resume={"approved": False}),
            config=config,
        )

        print("Configuration verification failed.")
        print("Status:", result["status"])
        return

    # 4. Approve execution budget

    execution_budget = 10

    budget_approved = ask_approval(
        f"Approve {execution_budget} live evaluations? (y/n): "
    )

    if not budget_approved:

        result = experiment_graph.invoke(
            Command(resume={"approved": False}),
            config=config,
        )

        print("Status:", result["status"])
        return

    # 5. Execute experiment and analyze results

    print("\nExecuting approved experiment...")

    result = experiment_graph.invoke(
        Command(
            resume={
                "approved": True,
                "execution_budget": execution_budget,
                "configuration_verified": True,
            }
        ),
        config=config,
    )

    if result["status"] == "configuration_verification_failed":

        print("\n--- Execution Blocked ---")
        print("Reason:", result.get("error"))
        return

    print("\n--- Experiment Results ---")

    print(
        json.dumps(
            result["experiment_results"]["summary"],
            indent=2,
        )
    )

    print("\n--- AI Recommendation ---")

    print(
        json.dumps(
            result["decision"],
            indent=2,
        )
    )

    # 6. Human recommendation approval

    decision_approved = ask_approval(
        "\nAccept AI recommendation? (y/n): "
    )

    final_result = experiment_graph.invoke(
        Command(
            resume={
                "approved": decision_approved,
            }
        ),
        config=config,
    )

    print("\n--- Final Workflow State ---")

    print("Thread ID:", thread_id)
    print("Status:", final_result["status"])

    print(
        "Experiment Run ID:",
        final_result["experiment_results"]["run_id"],
    )

    print(
        "Recommendation:",
        final_result["decision"]["recommendation"],
    )

    print(
        "Recommendation Accepted:",
        final_result["decision_approved"],
    )

    print("\nWorkflow completed.")
    print("No feature flags were modified.")


if __name__ == "__main__":
    main()