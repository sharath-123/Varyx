import os

from dotenv import load_dotenv
import flag_engine
from flagsmith import Flagsmith

load_dotenv()

environment_key = os.getenv("FLAGSMITH_ENVIRONMENT_KEY")

if not environment_key:
    raise ValueError("FLAGSMMITH_ENVIRONMENT_KEY is missing")

flagsmith = Flagsmith(
    environment_key= environment_key
)

flags = flagsmith.get_environment_flags()

is_enabled = flags.is_feature_enabled("show_demo_button")
feature_value = flags.get_feature_value("show_demo_button")

print("Flagsmith connected successfully!")
print("Feature enabled:", is_enabled)
print("Feature value:", feature_value)