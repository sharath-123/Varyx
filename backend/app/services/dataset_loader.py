import json
from pathlib import Path

from app.schemas.evaluation import EvaluationQuestion


class DatasetLoader:

    @staticmethod
    def load() -> list[EvaluationQuestion]:

        dataset_path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "evaluation_dataset.json"
        )

        with dataset_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            data = json.load(file)

        return [
            EvaluationQuestion.model_validate(item)
            for item in data
        ]