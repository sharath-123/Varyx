from app.services.experiment_runner import ExperimentRunner
from app.services.prompt_builder import PromptStrategy


test_cases = {
    "control": PromptStrategy.BASIC,
    "basic": PromptStrategy.BASIC,
    "structured": PromptStrategy.STRUCTURED,
}

for variant, expected in test_cases.items():

    actual = ExperimentRunner.resolve_strategy(variant)

    assert actual == expected

    print(f"PASS: {variant} -> {actual.value}")


for variant in [None, "unknown"]:

    try:
        ExperimentRunner.resolve_strategy(variant)

    except ValueError:
        print(f"PASS: Rejected invalid variant {variant}")

    else:
        raise AssertionError(
            f"Invalid variant accepted: {variant}"
        )


print("\nAll variant mapping tests passed.")