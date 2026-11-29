from typing import TypedDict, NotRequired, Any


class ExperimentState(TypedDict):

    objective: str

    plan: NotRequired[dict[str, Any]]

    approved: NotRequired[bool]

    execution_budget: NotRequired[int]

    experiment_results: NotRequired[dict[str, Any]]

    decision: NotRequired[dict[str, Any]]

    decision_approved: NotRequired[bool]

    status: NotRequired[str]

    error: NotRequired[str | None]

    verification: NotRequired[dict[str, Any]]

    configuration_verified: NotRequired[bool]