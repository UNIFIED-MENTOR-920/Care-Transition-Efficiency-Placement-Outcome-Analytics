from fastapi import APIRouter
from app.core.config import settings
from app.services.data_service import data_service

router = APIRouter()


@router.get("/health", summary="Health Check")
def health_check():
    profile = data_service.get_profile()
    return {
        "status": "healthy",
        "app_name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "data_loaded": not data_service.get_df_engineered().empty,
        "total_records": profile.get("clean_rows", 0),
        "data_quality_score": profile.get("quality_score", 0.0)
    }
