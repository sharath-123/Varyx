from app.services.dataset_loader import DatasetLoader
from app.services.experiment_runner import ExperimentRunner


runner = ExperimentRunner()
dataset = DatasetLoader.load()

result = runner.run(
    identity="varyx_user_001",
    question=dataset[0],
)

print(result.model_dump_json(indent=2))