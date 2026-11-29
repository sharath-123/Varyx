from pydantic import BaseModel, Field


class FeatureVariant(BaseModel):
    id: int
    value: str
    weight: float = Field(ge=0, le=100)
    key: str | None = None


class ManagedFeature(BaseModel):
    id: int
    name: str
    description: str | None = None
    type: str
    default_value: str | None = None
    enabled: bool
    variants: list[FeatureVariant] = Field(
        default_factory=list
    )

class ExperimentVerification(BaseModel):

    feature_name: str

    feature_id: int

    experiment_id: str

    verified: bool

    checked_identities: int

    enrolled_identities: int

    observed_strategies: dict[str, int]

    checks: list[str]

    warnings: list[str] = Field(default_factory=list)