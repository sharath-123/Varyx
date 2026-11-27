import os
from collections import Counter

from dotenv import load_dotenv
from flagsmith import Flagsmith

load_dotenv()

environment_key = os.getenv("FLAGSMITH_ENVIRONMENT_KEY")

if not environment_key:
    raise ValueError("Flagsmith environment key is missing")

flagsmith = Flagsmith(environment_key=environment_key)

distribution = Counter()
total_users = 20

for i in range(1, total_users + 1):
    user_id = f"varyx_user_{i:03d}"

    flags = flagsmith.get_identity_flags(
        identifier=user_id
    )

    enabled = flags.is_feature_enabled("prompt_strategy")
    variant = flags.get_feature_value("prompt_strategy")

    if not enabled:
        raise RuntimeError("prompt_strategy is disabled")

    distribution[variant] += 1

    print(f"{user_id} -> {variant}")

print("\n--- Variant Distribution ---")

for variant, count in distribution.items():
    percentage = count / total_users * 100
    print(f"{variant}: {count} users ({percentage:.1f}%)")