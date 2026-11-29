from app.agents.planner import ExperimentPlanner

from app.services.flagsmith_management import (
    FlagsmithManagementService,
)


def main():

    print("--- Varyx Management Verification ---")

    planner = ExperimentPlanner()

    plan = planner.generate_plan(
        "Reduce LLM token consumption by at least "
        "20 percent without compromising correctness."
    )

    print("\nFeature:", plan.feature_name)

    management = FlagsmithManagementService()

    verification = management.verify_experiment(
        plan=plan,
        sample_size=20,
    )

    print("\n--- Verification Results ---")

    print(
        verification.model_dump_json(indent=2)
    )


if __name__ == "__main__":
    main()