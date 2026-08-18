from fastapi import FastAPI
from sqlalchemy import text

from app.api.auth import router as auth_router
from app.api.devices import router as devices_router
from app.api.facilities import router as facilities_router
from app.api.organizations import router as organizations_router
from app.core.database import engine
from app.api.datasets import router as datasets_router
from app.api.analytics import router as analytics_router
from app.api.forecasting import (
    router as forecasting_router,
)


app = FastAPI(
    title="Enterprise AI Autonomous Operations Intelligence Platform",
    version="1.0.0",
)


app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(facilities_router)
app.include_router(devices_router)
app.include_router(datasets_router)
app.include_router(analytics_router)
app.include_router(
    forecasting_router
)


@app.get("/")
def root():
    return {
        "message": "Enterprise AI Operations Platform is running"
    }


@app.get("/health")
def health_check():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }