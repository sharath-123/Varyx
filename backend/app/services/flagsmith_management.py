from app.core.config import get_settings
from app.schemas.management import ManagedFeature
from app.services.flagsmith_cli import FlagsmithCLI


class FlagsmithManagementService:

    def __init__(self):
        settings = get_settings()

        self.cli = FlagsmithCLI(
            project_id=settings.flagsmith_project_id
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
    