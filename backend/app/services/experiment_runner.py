from app.schemas.evaluation import (
    EvaluationQuestion,
    EvaluationResult,
)
from app.core.config import get_settings
from app.services.flagsmith_service import FlagsmithService
from app.services.llm_service import get_llm_service
from app.services.event_tracking import get_event_tracking_service
from app.services.prompt_builder import (
    PromptBuilder,
    PromptStrategy,
)
from app.services.evaluator import AnswerEvaluator


class ExperimentRunner:

    # Retained for backward compatibility with dry-run mode
    VARIANT_MAPPING = {
        "control": PromptStrategy.BASIC,
        "basic": PromptStrategy.BASIC,
        "structured": PromptStrategy.STRUCTURED,
        "Variant_1": PromptStrategy.STRUCTURED,
    }

    def __init__(self, live: bool = False):

        self.live = live
        self.feature_name = get_settings().experiment_feature_name

        self.flagsmith = FlagsmithService()
        self.llm = get_llm_service()
        self.evaluator = AnswerEvaluator()

        self.tracker = (
            get_event_tracking_service()
            if live else None
        )

    @classmethod
    def resolve_strategy(
        cls,
        variant: str | None,
    ) -> PromptStrategy:

        if variant is None:
            raise ValueError(
                "No prompt strategy assigned."
            )

        if variant not in cls.VARIANT_MAPPING:
            raise ValueError(
                f"Unsupported experiment variant: {variant}"
            )

        return cls.VARIANT_MAPPING[variant]

    def run(
        self,
        identity: str,
        question: EvaluationQuestion,
    ) -> EvaluationResult:

        experiment_id = None
        experiment_variant = None

        # 1. Resolve variant
        if self.live:

            assert self.tracker is not None

            flag = self.tracker.get_experiment_flag(
                feature_name=self.feature_name,
                identity=identity,
            )

            # Preserve original Flagsmith variant key
            experiment_variant = flag.variant

            # Use actual feature value for prompt execution
            if not isinstance(flag.value, str):
                raise ValueError(
                    f"Invalid prompt strategy value: {flag.value}"
                )

            strategy = PromptStrategy(flag.value)

            experiment = flag.experiment

            if experiment is None:
                raise ValueError(
                    "Experiment flag is not associated "
                    "with an experiment."
                )

            experiment_id = str(experiment.id)

        else:

            feature = self.flagsmith.get_feature(
                identity=identity,
                feature_name=self.feature_name,
            )

            if not feature.enabled:
                raise ValueError(
                    f"Feature '{self.feature_name}' is disabled."
                )

            strategy = self.resolve_strategy(
                feature.variant
            )

        # 2. Build prompt
        prompt = PromptBuilder.build(
            question.question,
            strategy,
        )

        # 3. Generate LLM response
        response = self.llm.generate(prompt)

        # 4. Evaluate correctness
        passed, score = self.evaluator.evaluate(
            response.content,
            question.expected_answers,
        )

        # 5. Submit metrics only in live mode
        if self.live:

            assert self.tracker is not None
            assert experiment_variant is not None

            self.tracker.track_evaluation(
                identity=identity,
                variant=experiment_variant,
                passed=passed,
                latency_ms=response.latency_ms,
                total_tokens=response.total_tokens,
                experiment_id=experiment_id,
                model=response.model,
            )

        # 6. Return structured evaluation result
        return EvaluationResult(
            identity=identity,
            question_id=question.id,
            question=question.question,
            variant=strategy,
            expected_answers=question.expected_answers,
            passed=passed,
            score=score,
            response=response,
        )