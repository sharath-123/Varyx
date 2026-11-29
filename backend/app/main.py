from fastapi import FastAPI
from app.api.management import router as management_router
from app.api.features import router as features_router
from app.core.config import get_settings
from fastapi.middleware.cors import CORSMiddleware
from app.api.agents import router as agents_router


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Agentic AI Experimentation Platform",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(
    features_router,
    prefix="/api/v1",
)

app.include_router(
    management_router,
    prefix="/api/v1",
)

app.include_router(
    agents_router,
    prefix="/api/v1",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
    }