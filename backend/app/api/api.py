from fastapi import APIRouter
from app.api.routes import health, analytics, forecasting, ml, optimization, copilot

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(forecasting.router, prefix="/forecasting", tags=["Forecasting"])
api_router.include_router(ml.router, prefix="/ml", tags=["Machine Learning"])
api_router.include_router(optimization.router, prefix="/optimization", tags=["Optimization"])
api_router.include_router(copilot.router, prefix="/copilot", tags=["AI Copilot"])
