from collections import Counter, defaultdict
from statistics import mean

from app.schemas.evaluation import EvaluationResult
from app.schemas.experiment import (
    ExperimentSummary,
    VariantMetrics,
)


class ExperimentAnalyzer:

    @staticmethod
    def analyze(
        run_id: str,
        results: list[EvaluationResult],
        execution_errors: int = 0,
    ) -> ExperimentSummary:

        groups = defaultdict(list)

        for result in results:
            groups[result.variant.value].append(result)

        variants = []

        for variant, items in groups.items():

            passed = sum(item.passed for item in items)

            tokens = [
                item.response.total_tokens
                for item in items
                if item.response.total_tokens is not None
            ]

            models = Counter(
                item.response.model
                for item in items
            )

            variants.append(
                VariantMetrics(
                    variant=variant,
                    samples=len(items),
                    passed=passed,
                    failed=len(items) - passed,
                    accuracy=round(
                        passed / len(items) * 100, 2
                    ),
                    average_latency_ms=round(
                        mean(
                            item.response.latency_ms
                            for item in items
                        ),
                        2,
                    ),
                    average_tokens=(
                        round(mean(tokens), 2)
                        if tokens else None
                    ),
                    models=dict(models),
                )
            )

        return ExperimentSummary(
            run_id=run_id,
            total_evaluations=(
                len(results) + execution_errors
            ),
            successful_evaluations=len(results),
            execution_errors=execution_errors,
            overall_accuracy=(
                round(
                    sum(item.passed for item in results)
                    / len(results) * 100,
                    2,
                )
                if results else None
            ),
            variants=variants,
        )