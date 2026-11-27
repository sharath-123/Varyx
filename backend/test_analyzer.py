import json
from pathlib import Path

from app.schemas.evaluation import EvaluationResult
from app.services.experiment_analyzer import (
    ExperimentAnalyzer,
)


path = Path(
    "data/results/dryrun_fef6f581_replayed.json"
)

data = json.loads(
    path.read_text(encoding="utf-8")
)

results = [
    EvaluationResult.model_validate(item)
    for item in data["results"]
]

summary = ExperimentAnalyzer.analyze(
    run_id=data["run_id"],
    results=results,
    execution_errors=len(data["errors"]),
)

print(summary.model_dump_json(indent=2))