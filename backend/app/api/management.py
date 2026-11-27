from fastapi import APIRouter, Depends, HTTPException

from app.schemas.management import ManagedFeature
from app.services.flagsmith_cli import FlagsmithCLIError
from app.services.flagsmith_management import (
    FlagsmithManagementService,
)


router = APIRouter(
    prefix="/management",
    tags=["Management"],
)


@router.get(
    "/features/{feature_name}",
    response_model=ManagedFeature,
)
def get_managed_feature(
    feature_name: str,
    service: FlagsmithManagementService = Depends(
        FlagsmithManagementService
    ),
):
    try:
        return service.get_feature(feature_name)

    except FlagsmithCLIError as exc:
        raise HTTPException(
            status_code=502,
            detail="Flagsmith management request failed",
        ) from exc