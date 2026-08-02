import numpy as np
import pandas as pd
from typing import Dict, Any, List


def evaluate_alerts(
    latest_row: pd.Series,
    ter_threshold: float = 0.35,
    backlog_threshold: float = 30.0,
    cu_threshold: float = 0.85
) -> List[Dict[str, Any]]:
    alerts = []
    
    current_ter = float(latest_row.get("Transfer_Efficiency_Ratio", 0))
    current_backlog = float(latest_row.get("Backlog_Accumulation_Rate", 0))
    current_cu = float(latest_row.get("Capacity_Utilization", 0))
    
    if current_ter < ter_threshold:
        alerts.append({
            "id": "ALERT_TER_LOW",
            "severity": "CRITICAL" if current_ter < 0.20 else "HIGH",
            "metric": "Transfer Efficiency Ratio (TER)",
            "current_value": round(current_ter, 4),
            "threshold": ter_threshold,
            "message": f"Transfer Efficiency Ratio ({current_ter:.2%}) is below danger threshold ({ter_threshold:.2%}). Risk of transfer delay."
        })

    if current_backlog > backlog_threshold:
        alerts.append({
            "id": "ALERT_BACKLOG_HIGH",
            "severity": "CRITICAL" if current_backlog > 50 else "HIGH",
            "metric": "Backlog Accumulation Rate",
            "current_value": round(current_backlog, 2),
            "threshold": backlog_threshold,
            "message": f"Daily Backlog Accumulation ({current_backlog:.0f} children) exceeds threshold ({backlog_threshold:.0f}). CBP custody bottleneck active."
        })

    if current_cu > cu_threshold:
        alerts.append({
            "id": "ALERT_CU_HIGH",
            "severity": "HIGH" if current_cu > 0.90 else "MEDIUM",
            "metric": "HHS Capacity Utilization",
            "current_value": round(current_cu, 4),
            "threshold": cu_threshold,
            "message": f"HHS Capacity Utilization ({current_cu:.1%}) exceeds warning threshold ({cu_threshold:.1%}). Shelter saturation risk."
        })

    return alerts


def calculate_optimization(df: pd.DataFrame, target_clearance_days: int = 14) -> Dict[str, Any]:
    """Calculate required daily transfer & discharge rates to optimize care flow."""
    if df.empty:
        return {}

    latest = df.iloc[-1]
    cbp_custody = float(latest.get("In_CBP_Custody", 0))
    hhs_care = float(latest.get("In_HHS_Care", 0))
    avg_apprehensions = float(df.tail(7)["Apprehended_CBP"].mean())
    avg_transfers = float(df.tail(7)["Transferred_Out_CBP"].mean())
    avg_discharges = float(df.tail(7)["Discharged_HHS"].mean())

    # Required daily transfers to clear CBP custody backlog in target_clearance_days
    required_daily_transfers = avg_apprehensions + (cbp_custody / max(1, target_clearance_days))
    transfer_delta = required_daily_transfers - avg_transfers

    # Required daily discharges to maintain HHS capacity
    required_daily_discharges = avg_transfers + ((hhs_care - 2000) / max(1, target_clearance_days))
    discharge_delta = required_daily_discharges - avg_discharges

    return {
        "current_cbp_custody": cbp_custody,
        "current_hhs_care": hhs_care,
        "7day_avg_apprehensions": round(avg_apprehensions, 1),
        "7day_avg_transfers": round(avg_transfers, 1),
        "7day_avg_discharges": round(avg_discharges, 1),
        "target_clearance_days": target_clearance_days,
        "recommended_daily_transfers": round(required_daily_transfers, 1),
        "transfer_capacity_gap": round(transfer_delta, 1),
        "recommended_daily_discharges": round(required_daily_discharges, 1),
        "discharge_capacity_gap": round(discharge_delta, 1),
        "status": "OPTIMAL" if transfer_delta <= 0 and discharge_delta <= 0 else "SURGE_REQUIRED"
    }


def simulate_scenario(
    df: pd.DataFrame,
    apprehension_change_pct: float = 0.0,
    transfer_capacity_change_pct: float = 0.0,
    simulation_days: int = 30
) -> Dict[str, Any]:
    """Run interactive what-if simulation for capacity planning."""
    if df.empty:
        return {}

    latest = df.iloc[-1]
    base_apprehension = float(df.tail(14)["Apprehended_CBP"].mean()) * (1 + apprehension_change_pct / 100.0)
    base_transfer_cap = float(df.tail(14)["Transferred_Out_CBP"].mean()) * (1 + transfer_capacity_change_pct / 100.0)
    base_discharge_cap = float(df.tail(14)["Discharged_HHS"].mean())

    cbp = float(latest.get("In_CBP_Custody", 0))
    hhs = float(latest.get("In_HHS_Care", 0))

    sim_cbp = []
    sim_hhs = []

    for day in range(simulation_days):
        # Daily flow step
        transferred = min(cbp + base_apprehension, base_transfer_cap)
        cbp = max(0, cbp + base_apprehension - transferred)
        
        discharged = min(hhs + transferred, base_discharge_cap)
        hhs = max(0, hhs + transferred - discharged)
        
        sim_cbp.append(round(cbp, 1))
        sim_hhs.append(round(hhs, 1))

    return {
        "simulation_days": simulation_days,
        "apprehension_change_pct": apprehension_change_pct,
        "transfer_capacity_change_pct": transfer_capacity_change_pct,
        "projected_cbp_custody": sim_cbp,
        "projected_hhs_care": sim_hhs,
        "final_cbp_custody": sim_cbp[-1],
        "final_hhs_care": sim_hhs[-1],
        "peak_cbp_custody": max(sim_cbp),
        "peak_hhs_care": max(sim_hhs)
    }
