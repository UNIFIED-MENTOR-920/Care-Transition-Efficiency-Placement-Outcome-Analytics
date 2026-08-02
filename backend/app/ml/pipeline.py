import os
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any


def load_raw_dataset(data_path: str) -> pd.DataFrame:
    """Load raw dataset with fallback file resolution."""
    if not os.path.exists(data_path):
        # Fallback search up directory tree
        alt_path = os.path.join(os.path.dirname(os.path.dirname(data_path)), "HHS_Unaccompanied_Alien_Children_Program.csv")
        if os.path.exists(alt_path):
            data_path = alt_path
        else:
            raise FileNotFoundError(f"Dataset not found at {data_path}")
            
    df = pd.read_csv(data_path)
    return df


def clean_dataset(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Clean numeric columns, parse dates, remove invalid rows."""
    df = df_raw.copy()
    
    col_map = {
        'Date': 'Date',
        'Children apprehended and placed in CBP custody*': 'Apprehended_CBP',
        'Children in CBP custody': 'In_CBP_Custody',
        'Children transferred out of CBP custody': 'Transferred_Out_CBP',
        'Children in HHS Care': 'In_HHS_Care',
        'Children discharged from HHS Care': 'Discharged_HHS'
    }
    
    # Rename matching columns
    renames = {k: v for k, v in col_map.items() if k in df.columns}
    df.rename(columns=renames, inplace=True)
    
    # Drop rows without date or all NaN
    df.dropna(how='all', inplace=True)
    if 'Date' in df.columns:
        df.dropna(subset=['Date'], inplace=True)
        df['Date'] = pd.to_datetime(df['Date'], format='mixed', dayfirst=False, errors='coerce')
        df.dropna(subset=['Date'], inplace=True)
        df.sort_values('Date', inplace=True)
        df.reset_index(drop=True, inplace=True)
    
    numeric_cols = ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP', 'In_HHS_Care', 'Discharged_HHS']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace(',', '', regex=False)
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        else:
            df[col] = 0
            
    return df


def engineer_features(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Perform full feature engineering and KPI calculations."""
    fe = df_clean.copy()
    
    # Time features
    fe['Year'] = fe['Date'].dt.year
    fe['Quarter'] = fe['Date'].dt.quarter
    fe['Month'] = fe['Date'].dt.month
    fe['Week_Number'] = fe['Date'].dt.isocalendar().week.astype(int)
    fe['Day'] = fe['Date'].dt.day
    fe['Day_Name'] = fe['Date'].dt.day_name()
    fe['Month_Name'] = fe['Date'].dt.month_name()
    fe['Weekend_Flag'] = (fe['Date'].dt.dayofweek >= 5).astype(int)
    fe['Day_of_Week'] = fe['Date'].dt.dayofweek
    fe['Year_Month'] = fe['Date'].dt.to_period('M').astype(str)
    
    base_cols = ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP', 'In_HHS_Care', 'Discharged_HHS']
    
    # Moving Averages
    for c in base_cols:
        fe[f'{c}_MA7'] = fe[c].rolling(7, min_periods=1).mean().round(2)
        fe[f'{c}_MA30'] = fe[c].rolling(30, min_periods=1).mean().round(2)
        
    # Growth Rates
    fe['Daily_Apprehension_Growth'] = fe['Apprehended_CBP'].pct_change().fillna(0).round(4)
    fe['Daily_Transfer_Growth'] = fe['Transferred_Out_CBP'].pct_change().fillna(0).round(4)
    fe['Daily_Discharge_Growth'] = fe['Discharged_HHS'].pct_change().fillna(0).round(4)
    fe['Daily_HHS_Growth'] = fe['In_HHS_Care'].pct_change().fillna(0).round(4)
    
    # Cumulative Metrics
    fe['Cumulative_Apprehensions'] = fe['Apprehended_CBP'].cumsum()
    fe['Cumulative_Transfers'] = fe['Transferred_Out_CBP'].cumsum()
    fe['Cumulative_Discharges'] = fe['Discharged_HHS'].cumsum()
    
    # Ratios & Operational KPIs
    fe['Transfer_Efficiency_Ratio'] = np.where(
        fe['In_CBP_Custody'] > 0,
        (fe['Transferred_Out_CBP'] / fe['In_CBP_Custody']).round(4),
        0.0
    )
    
    fe['Discharge_Effectiveness_Index'] = np.where(
        fe['In_HHS_Care'] > 0,
        (fe['Discharged_HHS'] / fe['In_HHS_Care']).round(6),
        0.0
    )
    
    fe['Pipeline_Throughput'] = np.where(
        fe['Apprehended_CBP'] > 0,
        (fe['Discharged_HHS'] / fe['Apprehended_CBP']).round(4),
        0.0
    )
    
    fe['Backlog_Accumulation_Rate'] = fe['In_CBP_Custody'] - fe['Transferred_Out_CBP']
    
    fe['Care_Load_Ratio'] = np.where(
        fe['Discharged_HHS'] > 0,
        (fe['In_HHS_Care'] / fe['Discharged_HHS']).round(2),
        0.0
    )
    
    fe['Net_Flow'] = fe['Apprehended_CBP'] - fe['Discharged_HHS']
    
    max_hhs = fe['In_HHS_Care'].max()
    fe['Capacity_Utilization'] = ((fe['In_HHS_Care'] / max_hhs).round(4) if max_hhs > 0 else 0.0)
    
    fe['Backlog_Severity'] = pd.cut(
        fe['Backlog_Accumulation_Rate'],
        bins=[-np.inf, 0, 20, 50, np.inf],
        labels=['Low', 'Medium', 'High', 'Critical']
    ).astype(str)
    
    fe['Outcome_Stability_Score'] = fe['Discharged_HHS'].rolling(30, min_periods=1).std().fillna(0).round(2)
    
    fe.replace([np.inf, -np.inf], 0, inplace=True)
    return fe


def profile_dataset(df_raw: pd.DataFrame, df_clean: pd.DataFrame) -> Dict[str, Any]:
    """Generate data profiling metadata and quality scores."""
    total_cells = df_raw.size
    missing_cells = int(df_raw.isnull().sum().sum())
    completeness = round((1.0 - (missing_cells / total_cells if total_cells > 0 else 0)) * 100, 2)
    
    quality_score = max(50.0, min(100.0, completeness))
    grade = "A+" if quality_score >= 95 else "A" if quality_score >= 90 else "B"
    
    numeric_cols = ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP', 'In_HHS_Care', 'Discharged_HHS']
    stats = {}
    for col in numeric_cols:
        if col in df_clean.columns:
            s = df_clean[col]
            stats[col] = {
                "mean": round(float(s.mean()), 2),
                "std": round(float(s.std()), 2),
                "min": float(s.min()),
                "max": float(s.max()),
                "median": float(s.median()),
                "q25": float(s.quantile(0.25)),
                "q75": float(s.quantile(0.75))
            }
            
    return {
        "raw_rows": int(df_raw.shape[0]),
        "raw_cols": int(df_raw.shape[1]),
        "clean_rows": int(df_clean.shape[0]),
        "clean_cols": int(df_clean.shape[1]),
        "completeness_pct": completeness,
        "quality_grade": grade,
        "quality_score": quality_score,
        "column_stats": stats,
        "date_min": str(df_clean['Date'].min().date()) if not df_clean.empty else "",
        "date_max": str(df_clean['Date'].max().date()) if not df_clean.empty else ""
    }
