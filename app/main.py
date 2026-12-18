
from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="Voice AI infrastructure incident triage and dispatch system",
    version=settings.app_version,
    debug=settings.debug,
)


@app.get("/")
async def root():
    return {
        "project": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "status": "operational",
        "message": "GRIDLINE infrastructure dispatch system is starting.",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version,
    }
