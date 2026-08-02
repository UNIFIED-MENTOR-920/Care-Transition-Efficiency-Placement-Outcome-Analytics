from fastapi import APIRouter, Query
from app.services.data_service import data_service
from app.ml.forecasting_engine import run_forecast_models

router = APIRouter()


@router.get("/predict", summary="Run Multi-Model Forecasting")
def get_forecasting(
    target: str = Query("In_HHS_Care", description="Target variable (In_HHS_Care, Transferred_Out_CBP, Discharged_HHS, Apprehended_CBP)"),
    horizon: int = Query(30, description="Forecast horizon in days (30, 60, 90, 180, 365)")
):
    df = data_service.get_df_engineered()
    if df.empty:
        return {"error": "Dataset unavailable"}

    valid_targets = ['In_HHS_Care', 'Transferred_Out_CBP', 'Discharged_HHS', 'Apprehended_CBP']
    if target not in valid_targets:
        target = 'In_HHS_Care'

    forecast_results = run_forecast_models(df, target_col=target, horizon=horizon)
    return forecast_results
