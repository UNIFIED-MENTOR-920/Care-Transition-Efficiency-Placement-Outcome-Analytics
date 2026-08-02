from fastapi import APIRouter, Query
from app.services.data_service import data_service
from app.ml.optimization_engine import evaluate_alerts, calculate_optimization, simulate_scenario

router = APIRouter()


@router.get("/alerts", summary="Evaluate Operational Alerts")
def get_alerts(
    ter_threshold: float = Query(0.35, description="Transfer Efficiency Ratio alert threshold"),
    backlog_threshold: float = Query(30.0, description="Backlog accumulation rate alert threshold"),
    cu_threshold: float = Query(0.85, description="Capacity utilization threshold")
):
    df = data_service.get_df_engineered()
    if df.empty:
        return {"alerts": []}
    
    latest = df.iloc[-1]
    alerts = evaluate_alerts(latest, ter_threshold, backlog_threshold, cu_threshold)
    return {"alerts": alerts}


@router.get("/plan", summary="Get Care Flow Optimization Targets")
def get_optimization_plan(
    clearance_days: int = Query(14, description="Target backlog clearance window in days")
):
    df = data_service.get_df_engineered()
    plan = calculate_optimization(df, target_clearance_days=clearance_days)
    return plan


@router.get("/simulate", summary="Run What-If Scenario Simulation")
def get_scenario_simulation(
    apprehension_change: float = Query(0.0, description="Apprehension change percentage (e.g. +20, -15)"),
    transfer_capacity_change: float = Query(0.0, description="Transfer capacity change percentage"),
    days: int = Query(30, description="Simulation horizon in days")
):
    df = data_service.get_df_engineered()
    sim = simulate_scenario(df, apprehension_change_pct=apprehension_change, transfer_capacity_change_pct=transfer_capacity_change, simulation_days=days)
    return sim
