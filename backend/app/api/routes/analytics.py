from fastapi import APIRouter, Query
from typing import Optional
import pandas as pd
from app.services.data_service import data_service

router = APIRouter()


def filter_df_by_dates(df: pd.DataFrame, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
    filtered = df.copy()
    if start_date:
        filtered = filtered[filtered['Date'] >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered['Date'] <= pd.to_datetime(end_date)]
    return filtered


@router.get("/summary", summary="Get Analytics Summary & Profiling")
def get_analytics_summary():
    df = data_service.get_df_engineered()
    profile = data_service.get_profile()
    if df.empty:
        return {"error": "Empty dataset"}

    latest = df.iloc[-1]
    prev_30 = df.iloc[-31] if len(df) > 30 else df.iloc[0]

    return {
        "profile": profile,
        "latest_metrics": {
            "date": latest['Date'].strftime('%Y-%m-%d'),
            "apprehended_cbp": int(latest.get('Apprehended_CBP', 0)),
            "in_cbp_custody": int(latest.get('In_CBP_Custody', 0)),
            "transferred_out_cbp": int(latest.get('Transferred_Out_CBP', 0)),
            "in_hhs_care": int(latest.get('In_HHS_Care', 0)),
            "discharged_hhs": int(latest.get('Discharged_HHS', 0)),
            "transfer_efficiency_ratio": float(latest.get('Transfer_Efficiency_Ratio', 0)),
            "discharge_effectiveness_index": float(latest.get('Discharge_Effectiveness_Index', 0)),
            "pipeline_throughput": float(latest.get('Pipeline_Throughput', 0)),
            "backlog_accumulation_rate": float(latest.get('Backlog_Accumulation_Rate', 0)),
            "care_load_ratio": float(latest.get('Care_Load_Ratio', 0)),
            "net_flow": float(latest.get('Net_Flow', 0)),
            "capacity_utilization": float(latest.get('Capacity_Utilization', 0)),
            "backlog_severity": str(latest.get('Backlog_Severity', 'Low'))
        },
        "totals": {
            "total_apprehensions": int(df['Apprehended_CBP'].sum()),
            "total_transfers": int(df['Transferred_Out_CBP'].sum()),
            "total_discharges": int(df['Discharged_HHS'].sum()),
            "peak_hhs_care": int(df['In_HHS_Care'].max()),
            "peak_cbp_custody": int(df['In_CBP_Custody'].max())
        }
    }


@router.get("/series", summary="Get Time Series Data for Visualizations")
def get_time_series(
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    df = data_service.get_df_engineered()
    filtered = filter_df_by_dates(df, start_date, end_date)

    records = []
    for _, row in filtered.iterrows():
        records.append({
            "date": row['Date'].strftime('%Y-%m-%d'),
            "apprehended_cbp": int(row.get('Apprehended_CBP', 0)),
            "in_cbp_custody": int(row.get('In_CBP_Custody', 0)),
            "transferred_out_cbp": int(row.get('Transferred_Out_CBP', 0)),
            "in_hhs_care": int(row.get('In_HHS_Care', 0)),
            "discharged_hhs": int(row.get('Discharged_HHS', 0)),
            "apprehended_ma7": float(row.get('Apprehended_CBP_MA7', 0)),
            "in_cbp_ma7": float(row.get('In_CBP_Custody_MA7', 0)),
            "transferred_ma7": float(row.get('Transferred_Out_CBP_MA7', 0)),
            "in_hhs_ma7": float(row.get('In_HHS_Care_MA7', 0)),
            "discharged_ma7": float(row.get('Discharged_HHS_MA7', 0)),
            "ter": float(row.get('Transfer_Efficiency_Ratio', 0)),
            "dei": float(row.get('Discharge_Effectiveness_Index', 0)),
            "throughput": float(row.get('Pipeline_Throughput', 0)),
            "backlog_rate": float(row.get('Backlog_Accumulation_Rate', 0)),
            "net_flow": float(row.get('Net_Flow', 0)),
            "capacity_utilization": float(row.get('Capacity_Utilization', 0))
        })

    return {
        "count": len(records),
        "start_date": records[0]["date"] if records else "",
        "end_date": records[-1]["date"] if records else "",
        "series": records
    }
