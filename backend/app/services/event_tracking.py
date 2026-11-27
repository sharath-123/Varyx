from functools import lru_cache

from flagsmith import Flagsmith
from flagsmith.analytics import EventProcessorConfig
from flagsmith.models import Flag

from app.core.config import get_settings


class EventTrackingService:

    def __init__(self):
        settings = get_settings()

        self.client = Flagsmith(
            environment_key=settings.flagsmith_environment_key,
            enable_events=True,
            event_processor_config=EventProcessorConfig(
                max_buffer_items=1000,
                flush_interval_seconds=2.0,
            ),
        )

    def get_experiment_flag(
        self,
        feature_name: str,
        identity: str,
    ) -> Flag:

        flag = self.client.get_experiment_flag(
            feature_name=feature_name,
            identifier=identity,
        )

        if not isinstance(flag, Flag):
            raise ValueError(
                f"Feature '{feature_name}' not found."
            )

        if not flag.enabled:
            raise ValueError(
                f"Feature '{feature_name}' is disabled."
            )

        if not (
            flag.experiment
            and flag.experiment.in_experiment
        ):
            raise ValueError(
                f"Identity '{identity}' is not enrolled "
                "in a running experiment."
            )

        if flag.variant is None:
            raise ValueError(
                "No experiment variant assigned."
            )

        return flag

    def track_event(
        self,
        event_name: str,
        identity: str,
        value: float | None = None,
        metadata: dict | None = None,
    ) -> None:

        self.client.track_event(
            event_name,
            identifier=identity,
            value=value,
            metadata=metadata,
        )

    def track_evaluation(
        self,
        identity: str,
        variant: str,
        passed: bool,
        latency_ms: float,
        total_tokens: int | None = None,
        experiment_id: str | None = None,
        model: str | None = None,
    ) -> None:

        metadata = {
            "variant": variant,
            "source": "varyx_evaluation",
        }

        if experiment_id is not None:
            metadata["experiment_id"] = experiment_id

        if model is not None:
            metadata["model"] = model

        self.track_event(
            event_name=(
                "answer_passed" if passed else "answer_failed"
            ),
            identity=identity,
            metadata=metadata,
        )

        self.track_event(
            event_name="llm_latency",
            identity=identity,
            value=latency_ms,
            metadata=metadata,
        )

        if total_tokens is not None:
            self.track_event(
                event_name="llm_token_usage",
                identity=identity,
                value=float(total_tokens),
                metadata=metadata,
            )


@lru_cache
def get_event_tracking_service() -> EventTrackingService:
    return EventTrackingService()