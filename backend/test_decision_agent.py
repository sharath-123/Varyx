import json
from pathlib import Path

from app.agents.decision_agent import DecisionAgent


def main():

    results_path = Path(
        "data/results/live_b2c02f6f.json"
    )

    if not results_path.exists():
        raise FileNotFoundError(results_path)

    data = json.loads(
        results_path.read_text(encoding="utf-8")
    )

    experiment_data = {
        "summary": data["summary"],
        "observations": [
            {
                "variant": result["variant"],
                "question_id": result["question_id"],
                "passed": result["passed"],
                "latency_ms": result["response"]["latency_ms"],
                "total_tokens": result["response"]["total_tokens"],
                "model": result["response"]["model"],
            }
            for result in data["results"]
        ],
        "execution_errors": len(data.get("errors", [])),
        "limitations": [
            "Small evaluation sample size.",
            "Dynamic LLM model routing.",
            "Historical Flagsmith exposures may include "
            "failed evaluations.",
            "Keyword-based correctness evaluation.",
        ],
    }

    agent = DecisionAgent()

    print("--- Varyx AI Decision Agent ---")

    print("\nAnalyzing experiment results...")

    decision = agent.analyze(experiment_data)

    print("\n--- AI Recommendation ---")

    print(decision.model_dump_json(indent=2))


if __name__ == "__main__":
    main()