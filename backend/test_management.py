import json

from app.services.flagsmith_management import (
    FlagsmithManagementService,
)


service = FlagsmithManagementService()

feature = service.get_feature("prompt_strategy")

print(json.dumps(feature, indent=2))