from pydantic import BaseModel

class FeatureResponse(BaseModel):
    identity: str
    feature_name: str
    enabled: bool
    variant: str | None = None