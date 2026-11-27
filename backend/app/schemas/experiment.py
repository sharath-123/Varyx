from pydantic import BaseModel, Field


class VariantMetrics(BaseModel):

    variant: str
    samples: int
    passed: int
    failed: int

    accuracy: float = Field(ge=0, le=100)

    average_latency_ms: float
    average_tokens: float | None = None

    models: dict[str, int] = Field(
        default_factory=dict
    )


class ExperimentSummary(BaseModel):

    run_id: str
    total_evaluations: int
    successful_evaluations: int
    execution_errors: int
    overall_accuracy: float | None

    variants: list[VariantMetrics]