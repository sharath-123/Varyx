from app.services.evaluator import AnswerEvaluator
from app.services.dataset_loader import DatasetLoader


evaluator = AnswerEvaluator()

test_cases = [
    # Original test cases
    ("New Delhi", ["New Delhi"], True),
    ("The capital is **New Delhi**.", ["New Delhi"], True),
    ("new delhi", ["New Delhi"], True),
    ("Mumbai", ["New Delhi"], False),
    ("Australia", ["Au"], False),
    ("The chemical symbol is Au.", ["Au"], True),
    ("The answer is 312.", ["12"], False),
    ("The answer is 12.", ["12"], True),

    # LaTeX and mathematical notation regression tests
    (
        r"The time complexity is **$O(\log n)$**.",
        ["O(log n)"],
        True,
    ),
    (
        "O(log(n))",
        ["O(log n)"],
        True,
    ),
    (
        r"$O\left(\log n\right)$",
        ["O(log n)"],
        True,
    ),
    (
        "O(logn)",
        ["O(log n)"],
        True,
    ),
    (
        "The complexity is logarithmic.",
        ["O(log n)", "logarithmic"],
        True,
    ),
    (
        "The complexity is O(n).",
        ["O(log n)", "logarithmic"],
        False,
    ),
    (
        r"The complexity is $O(n^2)$.",
        ["O(log n)", "logarithmic"],
        False,
    ),
]

for index, (answer, expected, expected_result) in enumerate(
    test_cases, start=1
):

    passed, score = evaluator.evaluate(
        answer,
        expected,
    )

    assert passed == expected_result, (
        f"Test {index} failed: {answer}\n"
        f"Expected: {expected_result}\n"
        f"Received: {passed}"
    )

    assert score == float(expected_result), (
        f"Test {index}: Unexpected score {score}"
    )

    print(
        f"[{index}/{len(test_cases)}] "
        f"PASS: {answer} -> {passed}"
    )


dataset = DatasetLoader.load()

print("\n--- Evaluation Test Summary ---")
print(f"Total test cases: {len(test_cases)}")
print(f"Passed: {len(test_cases)}")
print("Failed: 0")
print(f"Dataset loaded: {len(dataset)} questions")
print("All evaluator tests passed.")