import json
import random
import time

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from app.services.dataset_loader import DatasetLoader
from app.services.experiment_runner import ExperimentRunner
from app.services.experiment_analyzer import ExperimentAnalyzer
from app.services.llm_service import get_llm_service


REPETITIONS = 3


def main():

    run_id = uuid4().hex[:8]

    # Preflight: verify LLM availability
    # before recording experiment exposures.
    print("Checking LLM availability...")

    get_llm_service().generate(
        "Respond with OK."
    )

    print("LLM preflight successful.")

    dataset = DatasetLoader.load()

    questions = [
        question
        for _ in range(REPETITIONS)
        for question in dataset
    ]

    random.Random(run_id).shuffle(questions)

    runner = ExperimentRunner(live=True)

    results = []
    errors = []

    print("\n--- Varyx Live Experiment ---")
    print("Run ID:", run_id)
    print("Evaluations:", len(questions))

    for index, question in enumerate(questions, start=1):

        identity = (
            f"varyx_live_{run_id}_{index:04d}"
        )

        try:

            result = runner.run(
                identity=identity,
                question=question,
            )

            results.append(result)

            print(
                f"[{index}/{len(questions)}] "
                f"{result.variant.value} | "
                f"{question.id} | "
                f"passed={result.passed} | "
                f"{result.response.latency_ms:.2f} ms | "
                f"tokens={result.response.total_tokens}"
            )

        except Exception as exc:

            errors.append({
                "identity": identity,
                "question_id": question.id,
                "error": str(exc),
            })

            print(
                f"[{index}/{len(questions)}] "
                f"ERROR: {exc}"
            )

        # Avoid unnecessary request bursts.
        time.sleep(0.5)

    summary = ExperimentAnalyzer.analyze(
        run_id=run_id,
        results=results,
        execution_errors=len(errors),
    )

    output = {
        "run_id": run_id,
        "mode": "live",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "evaluation_version": "v2",
        "results": [
            result.model_dump(mode="json")
            for result in results
        ],
        "errors": errors,
        "summary": summary.model_dump(mode="json"),
    }

    output_dir = Path("data/results")
    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        output_dir / f"live_{run_id}.json"
    )

    output_path.write_text(
        json.dumps(output, indent=2),
        encoding="utf-8",
    )

    # Allow queued Flagsmith events to flush.
    time.sleep(10)

    print("\n--- Experiment Summary ---")
    print(summary.model_dump_json(indent=2))

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    main()