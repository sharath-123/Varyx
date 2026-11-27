import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
from uuid import uuid4

from app.services.dataset_loader import DatasetLoader
from app.services.experiment_runner import ExperimentRunner


runner = ExperimentRunner()
dataset = DatasetLoader.load()

results = []
errors = []

run_id = uuid4().hex[:8]

for index, question in enumerate(dataset, start=1):

    identity = f"varyx_dryrun_{run_id}_{index:03d}"

    try:
        result = runner.run(
            identity=identity,
            question=question,
        )

        results.append(result)

        print(
            f"[{index}/{len(dataset)}] "
            f"{result.variant.value} | "
            f"{'PASS' if result.passed else 'FAIL'} | "
            f"{result.response.latency_ms} ms | "
            f"{result.response.total_tokens} tokens"
        )

    except Exception as exc:

        errors.append({
            "identity": identity,
            "question_id": question.id,
            "error": type(exc).__name__,
        })

        print(f"[{index}] ERROR: {type(exc).__name__}")


# Group results by variant

groups = defaultdict(list)

for result in results:
    groups[result.variant.value].append(result)


print("\n--- Experiment Summary ---")

for variant, items in groups.items():

    passed = sum(item.passed for item in items)

    tokens = [
        item.response.total_tokens
        for item in items
        if item.response.total_tokens is not None
    ]

    print(f"\nVariant: {variant}")
    print(f"Samples: {len(items)}")
    print(f"Passed: {passed}")
    print(f"Accuracy: {passed / len(items) * 100:.2f}%")

    print(
        "Average latency:",
        round(mean(
            item.response.latency_ms
            for item in items
        ), 2),
        "ms",
    )

    print(
        "Average tokens:",
        round(mean(tokens), 2) if tokens else "N/A",
    )


# Persist results locally

output_dir = Path("data/results")
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / f"dryrun_{run_id}.json"

with output_path.open("w", encoding="utf-8") as file:

    json.dump(
        {
            "run_id": run_id,
            "results": [
                result.model_dump(mode="json")
                for result in results
            ],
            "errors": errors,
        },
        file,
        indent=2,
    )

print(f"\nSuccessful evaluations: {len(results)}")
print(f"Execution errors: {len(errors)}")
print(f"Results saved to: {output_path}")