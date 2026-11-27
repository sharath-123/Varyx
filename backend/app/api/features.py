from fastapi import APIRouter, Depends

from app.schemas.feature import FeatureResponse
from app.services.flagsmith_service import FlagsmithService

router = APIRouter(
    prefix="/features",
    tags = ["Features"],
)

@router.get(
    "/{feature_name}",
    response_model=FeatureResponse,        
)
def get_feature(
    feature_name: str,
    identity: str,
    service: FlagsmithService = Depends(FlagsmithService),
):
    return service.get_feature(
        identity=identity,
        feature_name=feature_name,
    )