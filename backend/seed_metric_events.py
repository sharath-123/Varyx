import time
from uuid import uuid4

from app.services.event_tracking import (
    get_event_tracking_service,
)


tracker = get_event_tracking_service()

identity = f"varyx_metric_setup_{uuid4().hex[:8]}"

print("Registering metric events...")

tracker.track_event(
    event_name="llm_token_usage",
    identity=identity,
    value=100,
    metadata={"source": "metric_setup"},
)

tracker.track_event(
    event_name="llm_latency",
    identity=identity,
    value=500.0,
    metadata={"source": "metric_setup"},
)

tracker.track_event(
    event_name="answer_passed",
    identity=identity,
    metadata={"source": "metric_setup"},
)

tracker.track_event(
    event_name="answer_failed",
    identity=identity,
    metadata={"source": "metric_setup"},
)

# Allow the SDK background processor to send events
time.sleep(10)

print("\n--- Metric Event Registration ---")
print("Identity:", identity)
print("llm_token_usage: submitted")
print("llm_latency: submitted")
print("answer_passed: submitted")
print("answer_failed: submitted")
print("\nCheck Flagsmith warehouse for ingestion.")