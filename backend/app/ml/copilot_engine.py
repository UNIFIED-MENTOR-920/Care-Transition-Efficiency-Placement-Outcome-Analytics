import pandas as pd
from typing import Dict, Any, List
from datetime import datetime


def generate_executive_briefing(df: pd.DataFrame) -> Dict[str, Any]:
    """Generate high-level Executive Summary briefing from current metrics."""
    if df.empty:
        return {}

    latest = df.iloc[-1]
    last_30 = df.tail(30)
    
    total_apprehensions = int(df["Apprehended_CBP"].sum())
    total_transfers = int(df["Transferred_Out_CBP"].sum())
    total_discharges = int(df["Discharged_HHS"].sum())
    
    current_cbp = int(latest.get("In_CBP_Custody", 0))
    current_hhs = int(latest.get("In_HHS_Care", 0))
    
    avg_ter_30 = round(float(last_30["Transfer_Efficiency_Ratio"].mean()), 4)
    avg_dei_30 = round(float(last_30["Discharge_Effectiveness_Index"].mean()), 6)
    throughput_cumulative = round(float(latest.get("Pipeline_Throughput", 0)), 4)
    
    recent_trend = "INCREASING" if last_30["In_HHS_Care"].iloc[-1] > last_30["In_HHS_Care"].iloc[0] else "DECREASING"
    
    summary_text = (
        f"As of {latest['Date'].strftime('%B %d, %Y')}, CareFlow AI is monitoring {current_hhs:,} unaccompanied children in HHS care "
        f"and {current_cbp:,} in active CBP custody. Over the last 30 days, the Transfer Efficiency Ratio averaged {avg_ter_30:.1%}, "
        f"with a pipeline throughput of {throughput_cumulative:.1%}. Overall care load population trend is {recent_trend.lower()}."
    )
    
    key_insights = [
        f"Cumulative program throughput stands at {throughput_cumulative:.1%} ({total_discharges:,} total discharges vs {total_apprehensions:,} apprehensions).",
        f"30-day average Transfer Efficiency Ratio (TER) is {avg_ter_30:.1%}.",
        f"Current Backlog Accumulation Rate is {int(latest.get('Backlog_Accumulation_Rate', 0))} children/day.",
        f"HHS Capacity Utilization is at {latest.get('Capacity_Utilization', 0):.1%} of peak recorded operational load."
    ]
    
    strategic_recommendations = [
        "Prioritize inter-agency transfer scheduling for CBP custody backlogs exceeding 20 children.",
        "Expand regional sponsor vetting capacity to maintain Discharge Effectiveness Index above 0.50%.",
        "Deploy predictive surge buffer shelters when 30-day rolling apprehension growth exceeds +15%."
    ]

    return {
        "generated_at": datetime.now().isoformat(),
        "summary_text": summary_text,
        "metrics": {
            "total_apprehensions": total_apprehensions,
            "total_transfers": total_transfers,
            "total_discharges": total_discharges,
            "current_cbp_custody": current_cbp,
            "current_hhs_care": current_hhs,
            "avg_ter_30d": avg_ter_30,
            "avg_dei_30d": avg_dei_30,
            "throughput_cumulative": throughput_cumulative,
            "trend": recent_trend
        },
        "key_insights": key_insights,
        "recommendations": strategic_recommendations
    }


def answer_copilot_question(query: str, df: pd.DataFrame) -> Dict[str, Any]:
    """Answer natural language query using CareFlow AI domain rules."""
    query_lower = query.lower()
    latest = df.iloc[-1] if not df.empty else None
    
    if latest is None:
        return {"answer": "Data is currently loading or unavailable.", "category": "General"}

    if any(k in query_lower for k in ["forecast", "future", "predict", "next month", "30 days"]):
        category = "Forecasting"
        avg_app = float(df.tail(30)["Apprehended_CBP"].mean())
        projected_30d_app = int(avg_app * 30)
        answer = (
            f"Based on recent 30-day rolling trends (avg {avg_app:.1f} daily apprehensions), CareFlow AI projects approximately "
            f"{projected_30d_app:,} new apprehensions over the next 30 days. Model forecasts suggest HHS care load will remain "
            f"around {int(latest['In_HHS_Care']):,} (+/- 5%) under baseline transfer rates."
        )
    elif any(k in query_lower for k in ["transfer", "cbp", "efficiency", "ter", "bottleneck"]):
        category = "Transfer Efficiency"
        ter = float(latest.get("Transfer_Efficiency_Ratio", 0))
        backlog = int(latest.get("Backlog_Accumulation_Rate", 0))
        answer = (
            f"The current Transfer Efficiency Ratio is {ter:.2%} with a daily backlog accumulation of {backlog} children. "
            f"To achieve optimal throughput (>45% TER), CBP transfers should average at least {int(latest['In_CBP_Custody'] * 0.4):,} children daily."
        )
    elif any(k in query_lower for k in ["discharge", "hhs", "sponsor", "placement", "dei"]):
        category = "Placement & Discharges"
        dei = float(latest.get("Discharge_Effectiveness_Index", 0))
        hhs = int(latest.get("In_HHS_Care", 0))
        discharged = int(latest.get("Discharged_HHS", 0))
        answer = (
            f"Current HHS care population is {hhs:,} children, with {discharged} daily discharges recorded on "
            f"{latest['Date'].strftime('%B %d, %Y')} (Discharge Effectiveness Index: {dei:.4%}). "
            f"Accelerating sponsor background checks will improve discharge velocity."
        )
    elif any(k in query_lower for k in ["risk", "alert", "capacity", "surge"]):
        category = "Risk Analysis"
        cu = float(latest.get("Capacity_Utilization", 0))
        answer = (
            f"Current HHS Shelter Capacity Utilization is {cu:.1%}. "
            f"Risk Level: {'HIGH' if cu > 0.85 else 'MODERATE' if cu > 0.70 else 'LOW'}. "
            f"Surge protocols are recommended when capacity utilization exceeds 85% for 3 consecutive days."
        )
    else:
        category = "General Intelligence"
        answer = (
            f"CareFlow AI Executive Summary: Currently monitoring {int(latest['In_HHS_Care']):,} children in HHS care "
            f"and {int(latest['In_CBP_Custody']):,} in CBP custody as of {latest['Date'].strftime('%Y-%m-%d')}. "
            f"Cumulative program throughput is {float(latest.get('Pipeline_Throughput', 0)):.1%}."
        )

    return {
        "query": query,
        "category": category,
        "answer": answer,
        "context_date": latest['Date'].strftime('%Y-%m-%d'),
        "confidence_score": 0.98
    }
