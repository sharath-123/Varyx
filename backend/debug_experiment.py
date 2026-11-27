from uuid import uuid4

from flagsmith import Flagsmith

from app.core.config import get_settings
from app.services.prompt_builder import PromptStrategy


settings = get_settings()

client = Flagsmith(
    environment_key=settings.flagsmith_environment_key,
    enable_events=False,
)

feature_name = settings.experiment_feature_name

print("Feature:", feature_name)

observed_strategies = set()

for index in range(10):

    identity = f"varyx_debug_{uuid4().hex}"

    flags = client.get_identity_flags(identity)
    flag = flags.get_flag(feature_name)

    print(f"\n--- Identity {index + 1} ---")
    print("Identity:", identity)
    print("Enabled:", flag.enabled)
    print("Variant:", getattr(flag, "variant", None))
    print("Feature Value:", flag.value)

    experiment = getattr(flag, "experiment", None)

    if not flag.enabled:
        raise RuntimeError("Feature is disabled.")

    if experiment is None or not experiment.in_experiment:
        raise RuntimeError("Identity is not enrolled.")

    print("Experiment ID:", experiment.id)
    print("Enrolled:", experiment.in_experiment)

    strategy = PromptStrategy(flag.value)
    observed_strategies.add(strategy.value)

    print("Resolved Strategy:", strategy.value)


print("\n--- Diagnostic Summary ---")
print("Observed strategies:", sorted(observed_strategies))

if observed_strategies == {"basic", "structured"}:
    print("PASS: Both prompt strategies verified.")
else:
    print("WARNING: Both strategies have not been observed.")