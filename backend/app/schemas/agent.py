from typing import Literal

from pydantic import BaseModel, Field


class ExperimentObjective(BaseModel):
    objective: str = Field(min_length=10)


class ExperimentVariant(BaseModel):
    name: str
    value: Literal["basic", "structured"]
    description: str
    weight: int = Field(ge=0, le=100)


class ExperimentMetric(BaseModel):
    name: str
    event_name: Literal[
        "llm_token_usage",
        "llm_latency",
        "answer_passed",
    ]
    aggregation: Literal["mean", "occurrence"]
    direction: Literal["increase", "decrease"]


class SuccessCriteria(BaseModel):
    minimum_token_reduction_percent: float = Field(
        ge=0, le=100
    )
    minimum_latency_reduction_percent: float = Field(
        ge=0, le=100
    )
    maximum_accuracy_drop_percentage_points: float = Field(
        ge=0, le=100
    )


class ExperimentPlan(BaseModel):
    name: str
    objective: str
    hypothesis: str
    feature_name: str

    control: ExperimentVariant
    treatment: ExperimentVariant

    primary_metric: ExperimentMetric
    secondary_metrics: list[ExperimentMetric]

    success_criteria: SuccessCriteria

    sample_size: int = Field(ge=10, le=1000)
    participation_percent: int = Field(
        default=100, ge=1, le=100
    )

    rationale: str

class ExperimentDecision(BaseModel):

    recommendation: Literal[
        "rollout_treatment",
        "retain_control",
        "continue_experiment",
    ]

    confidence: Literal["low", "medium", "high"]

    summary: str

    findings: list[str]

    risks: list[str]

    next_actions: list[str]

    requires_human_approval: Literal[True] = True