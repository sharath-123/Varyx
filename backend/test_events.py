import time

from app.services.event_tracking import (
    get_event_tracking_service,
)


service = get_event_tracking_service()

service.track_event(
    event_name="varyx_connection_test",
    identity="varyx_test_002",
    metadata={
        "source": "event_tracking_service",
    },
)

time.sleep(5)

print("Event tracking service test completed.")