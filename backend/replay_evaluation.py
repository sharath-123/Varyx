import json
from pathlib import Path

from app.services.evaluator import AnswerEvaluator


evaluator = AnswerEvaluator()

source_path = Path(
    "data/results/dryrun_fef6f581.json"
)

data = json.loads(
    source_path.read_text(encoding="utf-8")
)

changes = 0

for result in data["results"]:

    old_passed = result["passed"]

    passed, score = evaluator.evaluate(
        answer=result["response"]["content"],
        expected_answers=result["expected_answers"],
    )

    result["passed"] = passed
    result["score"] = score

    if old_passed != passed:

        changes += 1

        print(
            f"{result['question_id']} | "
            f"{result['variant']} | "
            f"{old_passed} -> {passed}"
        )

output_path = source_path.with_name(
    f"{source_path.stem}_replayed.json"
)

data["evaluation_version"] = "v2"
data["replayed_from"] = source_path.name

output_path.write_text(
    json.dumps(data, indent=2),
    encoding="utf-8",
)

print(f"\nEvaluations replayed: {len(data['results'])}")
print(f"Changed evaluations: {changes}")
print("LLM API calls: 0")
print(f"Results saved to: {output_path}")