from fastapi import FastAPI
from app.api.management import router as management_router
from app.api.features import router as features_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Agentic AI Experimentation Platform",
)

app.include_router(
    features_router,
    prefix="/api/v1",
)

app.include_router(
    management_router,
    prefix="/api/v1",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
    }