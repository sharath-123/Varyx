from app.agents.planner import ExperimentPlanner


def main():

    planner = ExperimentPlanner()

    objective = (
        "Reduce average LLM token consumption by at least "
        "20 percent while maintaining answer correctness "
        "and minimizing response latency."
    )

    print("--- Varyx AI Experiment Planner ---")
    print("Objective:", objective)

    print("\nGenerating experiment plan...")

    plan = planner.generate_plan(objective)

    print("\n--- Generated Experiment Plan ---")

    print(plan.model_dump_json(indent=2))

    print("\nPlan validation successful.")
    print("Status: Awaiting human approval.")


if __name__ == "__main__":
    main()