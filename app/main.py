from fastapi import FastAPI

from app.core.config import settings
from app.api.routers import api_router


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Social Media Backend REST API"
)


app.include_router(api_router)


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Welcome to Social API"
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy"
    }