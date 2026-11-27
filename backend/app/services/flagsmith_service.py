from flagsmith import Flagsmith

from app.core.config import Settings, get_settings
from app.schemas.feature import FeatureResponse

class FlagsmithService:

    def __init__(self):
        settings = get_settings()

        self.client = Flagsmith(
            environment_key = settings.flagsmith_environment_key
        )

    def get_feature(
        self,
        identity: str,
        feature_name: str,
    ) -> FeatureResponse :

        flags = self.client.get_identity_flags(
            identifier=identity
        )

        enabled = flags.is_feature_enabled(feature_name)
        value = flags.get_feature_value(feature_name)

        return FeatureResponse(
            identity=identity,
            feature_name=feature_name,
            enabled = enabled,
            variant=str(value) if value is not None else None
        )