from fastapi import APIRouter
import numpy as np
import pandas as pd
from app.services.data_service import data_service

router = APIRouter()


@router.get("/diagnostics", summary="Get ML Feature Diagnostics & Correlation")
def get_ml_diagnostics():
    df = data_service.get_df_engineered()
    if df.empty:
        return {"error": "Dataset empty"}

    numeric_cols = [
        'Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP',
        'In_HHS_Care', 'Discharged_HHS', 'Transfer_Efficiency_Ratio',
        'Discharge_Effectiveness_Index', 'Backlog_Accumulation_Rate'
    ]
    
    existing_cols = [c for c in numeric_cols if c in df.columns]
    corr_matrix = df[existing_cols].corr().fillna(0).round(4).to_dict()

    # Feature Importance estimation for In_HHS_Care
    from sklearn.ensemble import RandomForestRegressor
    fcols = [c for c in existing_cols if c != 'In_HHS_Care']
    X = df[fcols].fillna(0).values
    y = df['In_HHS_Care'].fillna(0).values
    
    rf = RandomForestRegressor(n_estimators=50, random_state=42)
    rf.fit(X, y)
    
    importances = [
        {"feature": name, "importance": round(float(imp), 4)}
        for name, imp in zip(fcols, rf.feature_importances_)
    ]
    importances.sort(key=lambda x: x["importance"], reverse=True)

    return {
        "target": "In_HHS_Care",
        "correlation_matrix": corr_matrix,
        "feature_importances": importances
    }
