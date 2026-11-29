from collections import Counter
from uuid import uuid4

from flagsmith import Flagsmith

from app.core.config import get_settings

from app.schemas.agent import ExperimentPlan

from app.schemas.management import (
    ManagedFeature,
    ExperimentVerification,
)

from app.services.flagsmith_cli import FlagsmithCLI


class FlagsmithManagementService:

    def __init__(self):

        self.settings = get_settings()

        self.cli = FlagsmithCLI(
            project_id=self.settings.flagsmith_project_id
        )

        self.sdk = Flagsmith(
            environment_key=self.settings.flagsmith_environment_key,
            enable_events=False,
        )

    def get_feature(
        self,
        feature_name: str,
    ) -> ManagedFeature:

        result = self.cli.execute(
            "feature",
            "get",
            feature_name,
        )

        return ManagedFeature.model_validate(result)

    def verify_experiment(
        self,
        plan: ExperimentPlan,
        sample_size: int = 20,
    ) -> ExperimentVerification:

        checks = []
        warnings = []

        if plan.feature_name != self.settings.experiment_feature_name:
            raise ValueError(
                "Plan feature does not match configured feature."
            )

        feature = self.get_feature(plan.feature_name)

        if feature.type.lower() != "multivariate":
            raise ValueError(
                "Experiment requires a multivariate feature."
            )

        checks.append("Multivariate feature exists.")

        if feature.default_value != plan.control.value:
            raise ValueError("Control value mismatch.")

        checks.append("Control value verified.")

        variant_values = {
            variant.value for variant in feature.variants
        }

        if plan.treatment.value not in variant_values:
            raise ValueError("Treatment value mismatch.")

        checks.append("Treatment value verified.")

        expected_strategies = {
            plan.control.value,
            plan.treatment.value,
        }

        observed = Counter()
        experiment_ids = set()
        enrolled = 0

        for _ in range(sample_size):

            identity = f"varyx_verify_{uuid4().hex}"

            flags = self.sdk.get_identity_flags(
                identifier=identity
            )

            flag = flags.get_flag(plan.feature_name)

            experiment = getattr(flag, "experiment", None)

            if not flag.enabled:
                raise ValueError(
                    "Feature is disabled in the environment."
                )

            if (
                not experiment
                or not experiment.in_experiment
            ):
                raise ValueError(
                    "Identity is not enrolled in the experiment."
                )

            if getattr(flag, "variant", None) is None:
                raise ValueError(
                    "Experiment variant is missing."
                )

            if flag.value not in expected_strategies:
                raise ValueError(
                    f"Unexpected strategy: {flag.value}"
                )

            experiment_ids.add(
                str(experiment.id)
            )

            observed[flag.value] += 1

            enrolled += 1

        if len(experiment_ids) != 1:
            raise ValueError(
                "Inconsistent experiment IDs detected."
            )

        if set(observed) != expected_strategies:
            raise ValueError(
                "Both experiment strategies were not observed."
            )

        checks.extend([
            "Environment feature is enabled.",
            "Experiment enrollment verified for sampled identities.",
            "Consistent experiment ID verified.",
            "Both prompt strategies observed.",
            "Exposure tracking disabled during verification.",
        ])

        warnings.extend([
            "Exact traffic allocation requires Admin API verification.",
            "Experiment metrics require Admin API verification.",
            "Project defaults may differ from environment state.",
        ])

        return ExperimentVerification(
            feature_name=feature.name,
            feature_id=feature.id,
            experiment_id=next(iter(experiment_ids)),
            verified=True,
            checked_identities=sample_size,
            enrolled_identities=enrolled,
            observed_strategies=dict(observed),
            checks=checks,
            warnings=warnings,
        )