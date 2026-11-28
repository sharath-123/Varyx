import json
import random
import time

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from app.services.dataset_loader import DatasetLoader
from app.services.experiment_runner import ExperimentRunner
from app.services.experiment_analyzer import ExperimentAnalyzer
from app.services.llm_service import get_llm_service


class ExperimentExecutor:

    def execute(
        self,
        sample_size: int = 30,
        live: bool = True,
    ) -> dict:

        if not 10 <= sample_size <= 100:
            raise ValueError(
                "Execution budget must be between 10 and 100."
            )

        run_id = uuid4().hex[:8]

        print("Checking LLM availability...")

        get_llm_service().generate("Respond with OK.")

        dataset = DatasetLoader.load()

        if not dataset:
            raise ValueError("Evaluation dataset is empty.")

        repetitions = (
            sample_size + len(dataset) - 1
        ) // len(dataset)

        questions = (dataset * repetitions)[:sample_size]

        random.Random(run_id).shuffle(questions)

        runner = ExperimentRunner(live=live)

        results = []
        errors = []

        print(f"\n--- Experiment Execution: {run_id} ---")

        for index, question in enumerate(questions, start=1):

            identity = (
                f"varyx_agent_{run_id}_{index:04d}"
            )

            try:

                result = runner.run(
                    identity=identity,
                    question=question,
                )

                results.append(result)

                print(
                    f"[{index}/{sample_size}] "
                    f"{result.variant.value} | "
                    f"{question.id} | "
                    f"passed={result.passed} | "
                    f"{result.response.latency_ms:.2f} ms"
                )

            except Exception as exc:

                errors.append({
                    "identity": identity,
                    "question_id": question.id,
                    "error": str(exc),
                })

                print(
                    f"[{index}/{sample_size}] ERROR: {exc}"
                )

            time.sleep(0.5)

        summary = ExperimentAnalyzer().analyze(
            run_id=run_id,
            results=results,
            execution_errors=len(errors),
        )

        output = {
            "run_id": run_id,
            "feature_name": runner.feature_name,
            "mode": "live" if live else "dry_run",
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

        results_dir = Path("data/results")

        results_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        results_path = (
            results_dir / f"agent_{run_id}.json"
        )

        results_path.write_text(
            json.dumps(output, indent=2),
            encoding="utf-8",
        )

        if live:
            print("Waiting for event delivery...")
            time.sleep(10)

        print(f"Results saved to: {results_path}")

        return output