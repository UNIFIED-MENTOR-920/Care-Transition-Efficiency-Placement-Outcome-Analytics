"""
============================================================================
CARE TRANSITION EFFICIENCY & PLACEMENT OUTCOME ANALYTICS
Steps 3-11: Feature Engineering, KPI Analysis, and Advanced Analytics
============================================================================
"""

import os
import sys
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
class CustomStats:
    @staticmethod
    def linregress(x, y):
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        n = len(x)
        if n < 2:
            return 0.0, np.mean(y) if n > 0 else 0.0, 0.0, 1.0, 0.0
        x_mean = np.mean(x)
        y_mean = np.mean(y)
        x_dev = x - x_mean
        y_dev = y - y_mean
        ss_x = np.sum(x_dev ** 2)
        ss_y = np.sum(y_dev ** 2)
        ss_xy = np.sum(x_dev * y_dev)
        if ss_x == 0:
            return 0.0, y_mean, 0.0, 1.0, 0.0
        slope = ss_xy / ss_x
        intercept = y_mean - slope * x_mean
        r = 0.0
        if ss_y > 0:
            r = ss_xy / np.sqrt(ss_x * ss_y)
        y_pred = intercept + slope * x
        residuals = y - y_pred
        rss = np.sum(residuals ** 2)
        if n > 2 and ss_x > 0:
            s_err = np.sqrt(rss / (n - 2))
            se = s_err / np.sqrt(ss_x)
            t_stat = r * np.sqrt((n - 2) / (1.0 - r**2 + 1e-15))
            from math import erf
            p = 1.0 - erf(abs(t_stat) / np.sqrt(2.0))
        else:
            se = 0.0
            p = 1.0
        return slope, intercept, r, p, se

stats = CustomStats()
from datetime import datetime

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'cleaned')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs', 'analysis')
VIZ_DIR = os.path.join(OUTPUT_DIR, 'visualizations')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(VIZ_DIR, exist_ok=True)

plt.style.use('seaborn-v0_8-darkgrid')
COLORS = ['#2196F3', '#FF5722', '#4CAF50', '#FFC107', '#9C27B0', '#00BCD4']


def load_clean_data():
    """Load the cleaned dataset."""
    df = pd.read_csv(os.path.join(DATA_DIR, 'uac_cleaned.csv'), parse_dates=['Date'])
    df.sort_values('Date', inplace=True)
    df.reset_index(drop=True, inplace=True)
    print(f"[INFO] Loaded cleaned dataset: {df.shape}")
    return df


# ============================================================================
# STEP 3: FEATURE ENGINEERING
# ============================================================================

def engineer_features(df):
    """Create all engineered features."""
    print("\n" + "=" * 80)
    print("STEP 3: FEATURE ENGINEERING")
    print("=" * 80)
    
    fe = df.copy()
    
    # ------- TIME FEATURES -------
    fe['Year'] = fe['Date'].dt.year
    fe['Quarter'] = fe['Date'].dt.quarter
    fe['Month'] = fe['Date'].dt.month
    fe['Week_Number'] = fe['Date'].dt.isocalendar().week.astype(int)
    fe['Day'] = fe['Date'].dt.day
    fe['Day_Name'] = fe['Date'].dt.day_name()
    fe['Month_Name'] = fe['Date'].dt.month_name()
    fe['Weekend_Flag'] = fe['Date'].dt.dayofweek.isin([5, 6]).astype(int)
    fe['Day_of_Week'] = fe['Date'].dt.dayofweek
    fe['Year_Month'] = fe['Date'].dt.to_period('M').astype(str)
    
    print("  [OK] Time features created")
    
    # ------- ROLLING METRICS -------
    for col in ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP',
                'In_HHS_Care', 'Discharged_HHS']:
        fe[f'{col}_MA7'] = fe[col].rolling(window=7, min_periods=1).mean().round(2)
        fe[f'{col}_MA30'] = fe[col].rolling(window=30, min_periods=1).mean().round(2)
    
    print("  [OK] Rolling metrics (7-day, 30-day MA) created")
    
    # ------- GROWTH METRICS -------
    fe['Daily_Apprehension_Growth'] = fe['Apprehended_CBP'].pct_change().round(4)
    fe['Daily_Transfer_Growth'] = fe['Transferred_Out_CBP'].pct_change().round(4)
    fe['Daily_Discharge_Growth'] = fe['Discharged_HHS'].pct_change().round(4)
    fe['Daily_HHS_Growth'] = fe['In_HHS_Care'].pct_change().round(4)
    
    print("  [OK] Growth metrics created")
    
    # ------- CUMULATIVE METRICS -------
    fe['Cumulative_Apprehensions'] = fe['Apprehended_CBP'].cumsum()
    fe['Cumulative_Transfers'] = fe['Transferred_Out_CBP'].cumsum()
    fe['Cumulative_Discharges'] = fe['Discharged_HHS'].cumsum()
    
    print("  [OK] Cumulative metrics created")
    
    # ------- PIPELINE / KPI METRICS -------
    # Transfer Efficiency Ratio = Transfers / CBP Custody
    fe['Transfer_Efficiency_Ratio'] = np.where(
        fe['In_CBP_Custody'] > 0,
        (fe['Transferred_Out_CBP'] / fe['In_CBP_Custody']).round(4),
        np.nan
    )
    
    # Discharge Effectiveness Index = Discharges / HHS Care
    fe['Discharge_Effectiveness_Index'] = np.where(
        fe['In_HHS_Care'] > 0,
        (fe['Discharged_HHS'] / fe['In_HHS_Care']).round(6),
        np.nan
    )
    
    # Pipeline Throughput = Cumulative Discharges / Cumulative Apprehensions
    fe['Pipeline_Throughput'] = np.where(
        fe['Cumulative_Apprehensions'] > 0,
        (fe['Cumulative_Discharges'] / fe['Cumulative_Apprehensions']).round(4),
        np.nan
    )
    
    # Backlog Accumulation Rate = CBP Custody - Transfers Out
    fe['Backlog_Accumulation_Rate'] = fe['In_CBP_Custody'] - fe['Transferred_Out_CBP']
    
    # Care Load Ratio = HHS Care / CBP Custody
    fe['Care_Load_Ratio'] = np.where(
        fe['In_CBP_Custody'] > 0,
        (fe['In_HHS_Care'] / fe['In_CBP_Custody']).round(2),
        np.nan
    )
    
    # Net Flow = Apprehensions - Discharges
    fe['Net_Flow'] = fe['Apprehended_CBP'] - fe['Discharged_HHS']
    
    # Capacity Utilization Score (normalized 0-1)
    hhs_max = fe['In_HHS_Care'].max()
    fe['Capacity_Utilization'] = (fe['In_HHS_Care'] / hhs_max).round(4) if hhs_max > 0 else 0
    
    print("  [OK] Pipeline/KPI metrics created")
    
    # ------- BACKLOG SEVERITY -------
    backlog_75 = fe['Backlog_Accumulation_Rate'].quantile(0.75)
    backlog_25 = fe['Backlog_Accumulation_Rate'].quantile(0.25)
    fe['Backlog_Severity'] = pd.cut(
        fe['Backlog_Accumulation_Rate'],
        bins=[-np.inf, backlog_25, backlog_75, np.inf],
        labels=['Low', 'Medium', 'High']
    )
    
    print("  [OK] Backlog severity classification created")
    
    # Replace inf/-inf with NaN
    fe.replace([np.inf, -np.inf], np.nan, inplace=True)
    
    total_features = len(fe.columns) - len(df.columns)
    print(f"\n  Total new features engineered: {total_features}")
    print(f"  Final dataset shape: {fe.shape}")
    
    return fe


# ============================================================================
# STEP 4-11: ANALYSIS FUNCTIONS
# ============================================================================

def care_pipeline_analysis(df):
    """Step 4: Care Pipeline Modeling - Calculate stage metrics."""
    print("\n" + "=" * 60)
    print("STEP 4: CARE PIPELINE ANALYSIS")
    print("=" * 60)
    
    pipeline = {
        'total_apprehensions': int(df['Apprehended_CBP'].sum()),
        'avg_cbp_custody': round(float(df['In_CBP_Custody'].mean()), 1),
        'total_transfers': int(df['Transferred_Out_CBP'].sum()),
        'avg_hhs_care': round(float(df['In_HHS_Care'].mean()), 1),
        'total_discharges': int(df['Discharged_HHS'].sum()),
        'overall_throughput': round(
            float(df['Discharged_HHS'].sum() / df['Apprehended_CBP'].sum()), 4
        ) if df['Apprehended_CBP'].sum() > 0 else 0
    }
    
    for k, v in pipeline.items():
        print(f"  {k}: {v}")
    
    return pipeline


def transfer_efficiency_analysis(df):
    """Step 5: Transition Efficiency Analysis."""
    print("\n" + "=" * 60)
    print("STEP 5: TRANSFER EFFICIENCY ANALYSIS")
    print("=" * 60)
    
    ter = df['Transfer_Efficiency_Ratio'].dropna()
    
    analysis = {
        'mean': round(float(ter.mean()), 4),
        'median': round(float(ter.median()), 4),
        'std': round(float(ter.std()), 4),
        'min': round(float(ter.min()), 4),
        'max': round(float(ter.max()), 4),
        'cv': round(float(ter.std() / ter.mean() * 100), 2) if ter.mean() > 0 else 0
    }
    
    # Monthly trend
    monthly = df.groupby('Year_Month')['Transfer_Efficiency_Ratio'].mean().round(4)
    analysis['monthly_trend'] = monthly.to_dict()
    
    # Quarterly trend
    quarterly = df.groupby(['Year', 'Quarter'])['Transfer_Efficiency_Ratio'].mean().round(4)
    analysis['quarterly_trend'] = {f"{y}-Q{q}": v for (y, q), v in quarterly.items()}
    
    print(f"  Mean TER:     {analysis['mean']}")
    print(f"  Median TER:   {analysis['median']}")
    print(f"  Std TER:      {analysis['std']}")
    print(f"  Range:        [{analysis['min']}, {analysis['max']}]")
    print(f"  CV:           {analysis['cv']}%")
    
    # Visualize
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Daily trend
    axes[0, 0].plot(df['Date'], df['Transfer_Efficiency_Ratio'], alpha=0.4, 
                     color='#2196F3', linewidth=0.8)
    ma30 = df['Transfer_Efficiency_Ratio'].rolling(30, min_periods=1).mean()
    axes[0, 0].plot(df['Date'], ma30, color='red', linewidth=2, label='30-Day MA')
    axes[0, 0].set_title('Daily Transfer Efficiency Ratio', fontweight='bold')
    axes[0, 0].set_ylabel('TER')
    axes[0, 0].legend()
    
    # Monthly trend
    monthly_df = df.groupby('Year_Month')['Transfer_Efficiency_Ratio'].mean()
    axes[0, 1].bar(range(len(monthly_df)), monthly_df.values, color='#4CAF50', alpha=0.7)
    axes[0, 1].set_title('Monthly Average TER', fontweight='bold')
    tick_step = max(1, len(monthly_df) // 12)
    axes[0, 1].set_xticks(range(0, len(monthly_df), tick_step))
    axes[0, 1].set_xticklabels(monthly_df.index[::tick_step], rotation=45, ha='right', fontsize=7)
    
    # Distribution
    axes[1, 0].hist(ter, bins=40, color='#FF5722', alpha=0.7, edgecolor='white')
    axes[1, 0].axvline(ter.mean(), color='blue', linestyle='--', label=f'Mean: {ter.mean():.3f}')
    axes[1, 0].set_title('TER Distribution', fontweight='bold')
    axes[1, 0].legend()
    
    # Quarterly boxplot
    quarters = []
    for (y, q), group in df.groupby(['Year', 'Quarter']):
        for val in group['Transfer_Efficiency_Ratio'].dropna():
            quarters.append({'Quarter': f"{y}-Q{q}", 'TER': val})
    q_df = pd.DataFrame(quarters)
    if len(q_df) > 0:
        q_labels = sorted(q_df['Quarter'].unique())
        q_data = [q_df[q_df['Quarter'] == q]['TER'].values for q in q_labels]
        try:
            bp = axes[1, 1].boxplot(q_data, patch_artist=True, tick_labels=q_labels)
        except TypeError:
            bp = axes[1, 1].boxplot(q_data, patch_artist=True, labels=q_labels)
        for patch, color in zip(bp['boxes'], COLORS * 10):
            patch.set_facecolor(color)
            patch.set_alpha(0.6)
        axes[1, 1].set_title('Quarterly TER Distribution', fontweight='bold')
        axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.suptitle('Transfer Efficiency Analysis', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'transfer_efficiency.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] transfer_efficiency.png")
    
    return analysis


def discharge_outcome_analysis(df):
    """Step 6: Discharge Outcome Analysis."""
    print("\n" + "=" * 60)
    print("STEP 6: DISCHARGE OUTCOME ANALYSIS")
    print("=" * 60)
    
    dei = df['Discharge_Effectiveness_Index'].dropna()
    
    analysis = {
        'mean': round(float(dei.mean()), 6),
        'median': round(float(dei.median()), 6),
        'std': round(float(dei.std()), 6),
        'min': round(float(dei.min()), 6),
        'max': round(float(dei.max()), 6),
    }
    
    # Best and worst periods
    monthly_dei = df.groupby('Year_Month')['Discharge_Effectiveness_Index'].mean()
    analysis['best_month'] = str(monthly_dei.idxmax())
    analysis['best_month_value'] = round(float(monthly_dei.max()), 6)
    analysis['worst_month'] = str(monthly_dei.idxmin())
    analysis['worst_month_value'] = round(float(monthly_dei.min()), 6)
    
    print(f"  Mean DEI:      {analysis['mean']}")
    print(f"  Median DEI:    {analysis['median']}")
    print(f"  Best Month:    {analysis['best_month']} ({analysis['best_month_value']})")
    print(f"  Worst Month:   {analysis['worst_month']} ({analysis['worst_month_value']})")
    
    # Visualize
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    axes[0, 0].plot(df['Date'], df['Discharge_Effectiveness_Index'], alpha=0.4,
                     color='#4CAF50', linewidth=0.8)
    ma30 = df['Discharge_Effectiveness_Index'].rolling(30, min_periods=1).mean()
    axes[0, 0].plot(df['Date'], ma30, color='red', linewidth=2, label='30-Day MA')
    axes[0, 0].set_title('Daily Discharge Effectiveness Index', fontweight='bold')
    axes[0, 0].legend()
    
    axes[0, 1].bar(range(len(monthly_dei)), monthly_dei.values, color='#2196F3', alpha=0.7)
    axes[0, 1].set_title('Monthly Average DEI', fontweight='bold')
    tick_step = max(1, len(monthly_dei) // 12)
    axes[0, 1].set_xticks(range(0, len(monthly_dei), tick_step))
    axes[0, 1].set_xticklabels(monthly_dei.index[::tick_step], rotation=45, ha='right', fontsize=7)
    
    axes[1, 0].hist(dei, bins=40, color='#FF5722', alpha=0.7, edgecolor='white')
    axes[1, 0].set_title('DEI Distribution', fontweight='bold')
    
    # Yearly trend
    yearly = df.groupby('Year')['Discharge_Effectiveness_Index'].mean()
    axes[1, 1].bar(yearly.index.astype(str), yearly.values, color='#9C27B0', alpha=0.7)
    axes[1, 1].set_title('Yearly Average DEI', fontweight='bold')
    
    plt.suptitle('Discharge Outcome Analysis', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'discharge_outcome.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] discharge_outcome.png")
    
    return analysis


def pipeline_throughput_analysis(df):
    """Step 7: Pipeline Throughput Analysis."""
    print("\n" + "=" * 60)
    print("STEP 7: PIPELINE THROUGHPUT ANALYSIS")
    print("=" * 60)
    
    pt = df['Pipeline_Throughput'].dropna()
    
    analysis = {
        'final_throughput': round(float(pt.iloc[-1]) if len(pt) > 0 else 0, 4),
        'mean': round(float(pt.mean()), 4),
        'trend': 'Improving' if pt.iloc[-1] > pt.iloc[0] else 'Declining' if len(pt) > 1 else 'N/A'
    }
    
    print(f"  Final Throughput:  {analysis['final_throughput']}")
    print(f"  Mean Throughput:   {analysis['mean']}")
    print(f"  Trend:             {analysis['trend']}")
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(df['Date'], df['Pipeline_Throughput'], color='#2196F3', linewidth=1.5)
    ax.axhline(y=1.0, color='green', linestyle='--', alpha=0.7, label='Ideal (1.0)')
    ax.fill_between(df['Date'], df['Pipeline_Throughput'], alpha=0.2, color='#2196F3')
    ax.set_title('Pipeline Throughput Over Time', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Cumulative Discharges / Cumulative Apprehensions')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'pipeline_throughput.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] pipeline_throughput.png")
    
    return analysis


def backlog_detection(df):
    """Step 8: Backlog & Delay Detection."""
    print("\n" + "=" * 60)
    print("STEP 8: BACKLOG & DELAY DETECTION")
    print("=" * 60)
    
    bar = df['Backlog_Accumulation_Rate'].dropna()
    
    severity_counts = df['Backlog_Severity'].value_counts().to_dict()
    
    analysis = {
        'mean_backlog': round(float(bar.mean()), 2),
        'max_backlog': round(float(bar.max()), 2),
        'min_backlog': round(float(bar.min()), 2),
        'severity_distribution': {str(k): int(v) for k, v in severity_counts.items()},
        'high_backlog_pct': round(
            severity_counts.get('High', 0) / len(df) * 100, 2
        )
    }
    
    # Identify high backlog periods
    high_backlog = df[df['Backlog_Severity'] == 'High']
    if len(high_backlog) > 0:
        analysis['high_backlog_start'] = str(high_backlog['Date'].min().date())
        analysis['high_backlog_end'] = str(high_backlog['Date'].max().date())
    
    print(f"  Mean Backlog:     {analysis['mean_backlog']}")
    print(f"  Max Backlog:      {analysis['max_backlog']}")
    print(f"  Severity Dist:    {analysis['severity_distribution']}")
    print(f"  High Backlog %:   {analysis['high_backlog_pct']}%")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Backlog over time
    axes[0, 0].plot(df['Date'], df['Backlog_Accumulation_Rate'], alpha=0.6, color='#FF5722')
    axes[0, 0].axhline(y=0, color='green', linestyle='--', alpha=0.7)
    axes[0, 0].fill_between(df['Date'], df['Backlog_Accumulation_Rate'],
                             where=df['Backlog_Accumulation_Rate'] > 0,
                             alpha=0.3, color='red', label='Positive Backlog')
    axes[0, 0].fill_between(df['Date'], df['Backlog_Accumulation_Rate'],
                             where=df['Backlog_Accumulation_Rate'] <= 0,
                             alpha=0.3, color='green', label='Negative Backlog')
    axes[0, 0].set_title('Backlog Accumulation Rate Over Time', fontweight='bold')
    axes[0, 0].legend()
    
    # Severity distribution
    sev_colors = {'Low': '#4CAF50', 'Medium': '#FFC107', 'High': '#FF5722'}
    sev_data = df['Backlog_Severity'].value_counts()
    axes[0, 1].pie(sev_data.values, labels=sev_data.index,
                    colors=[sev_colors.get(s, '#999') for s in sev_data.index],
                    autopct='%1.1f%%', startangle=90)
    axes[0, 1].set_title('Backlog Severity Distribution', fontweight='bold')
    
    # Monthly backlog
    monthly_backlog = df.groupby('Year_Month')['Backlog_Accumulation_Rate'].mean()
    colors_bar = ['#FF5722' if v > 0 else '#4CAF50' for v in monthly_backlog.values]
    axes[1, 0].bar(range(len(monthly_backlog)), monthly_backlog.values, color=colors_bar, alpha=0.7)
    axes[1, 0].set_title('Monthly Avg Backlog Rate', fontweight='bold')
    tick_step = max(1, len(monthly_backlog) // 12)
    axes[1, 0].set_xticks(range(0, len(monthly_backlog), tick_step))
    axes[1, 0].set_xticklabels(monthly_backlog.index[::tick_step], rotation=45, ha='right', fontsize=7)
    
    # Backlog histogram
    axes[1, 1].hist(bar, bins=40, color='#9C27B0', alpha=0.7, edgecolor='white')
    axes[1, 1].set_title('Backlog Distribution', fontweight='bold')
    axes[1, 1].axvline(bar.mean(), color='red', linestyle='--', label=f'Mean: {bar.mean():.1f}')
    axes[1, 1].legend()
    
    plt.suptitle('Backlog & Delay Detection Analysis', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'backlog_detection.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] backlog_detection.png")
    
    return analysis


def temporal_pattern_analysis(df):
    """Step 9: Temporal Pattern Analysis."""
    print("\n" + "=" * 60)
    print("STEP 9: TEMPORAL PATTERN ANALYSIS")
    print("=" * 60)
    
    # Weekday vs Weekend
    weekday_metrics = df.groupby('Weekend_Flag').agg({
        'Apprehended_CBP': 'mean',
        'Transferred_Out_CBP': 'mean',
        'Discharged_HHS': 'mean',
        'Transfer_Efficiency_Ratio': 'mean',
        'Discharge_Effectiveness_Index': 'mean'
    }).round(4)
    
    # Day of week patterns
    dow_metrics = df.groupby('Day_Name').agg({
        'Apprehended_CBP': 'mean',
        'Transferred_Out_CBP': 'mean',
        'Discharged_HHS': 'mean'
    }).round(2)
    
    # Monthly patterns
    monthly_metrics = df.groupby('Month').agg({
        'Apprehended_CBP': 'mean',
        'Transfer_Efficiency_Ratio': 'mean',
        'Discharge_Effectiveness_Index': 'mean'
    }).round(4)
    
    analysis = {
        'weekday_vs_weekend': weekday_metrics.to_dict(),
        'day_of_week': dow_metrics.to_dict(),
        'monthly_patterns': monthly_metrics.to_dict()
    }
    
    print("  Weekday vs Weekend Comparison:")
    print(weekday_metrics.to_string())
    
    # Visualize
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Day of week
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    dow_reindex = dow_metrics.reindex(day_order)
    dow_reindex.plot(kind='bar', ax=axes[0, 0], alpha=0.7)
    axes[0, 0].set_title('Average by Day of Week', fontweight='bold')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Monthly heatmap
    monthly_pivot = df.pivot_table(
        values='Apprehended_CBP', index='Month', columns='Year', aggfunc='mean'
    )
    sns.heatmap(monthly_pivot, annot=True, fmt='.0f', cmap='YlOrRd', ax=axes[0, 1])
    axes[0, 1].set_title('Monthly Apprehensions by Year', fontweight='bold')
    
    # Quarterly TER
    quarterly = df.groupby(['Year', 'Quarter'])['Transfer_Efficiency_Ratio'].mean()
    q_labels = [f"{y}-Q{q}" for y, q in quarterly.index]
    axes[1, 0].plot(range(len(quarterly)), quarterly.values, marker='o', color='#2196F3')
    axes[1, 0].set_title('Quarterly Transfer Efficiency', fontweight='bold')
    tick_step = max(1, len(q_labels) // 8)
    axes[1, 0].set_xticks(range(0, len(q_labels), tick_step))
    axes[1, 0].set_xticklabels([q_labels[i] for i in range(0, len(q_labels), tick_step)],
                                rotation=45, ha='right', fontsize=8)
    
    # Weekend flag comparison
    wkend = df.groupby('Weekend_Flag')[['Apprehended_CBP', 'Transferred_Out_CBP',
                                         'Discharged_HHS']].mean()
    wkend.index = ['Weekday', 'Weekend']
    wkend.plot(kind='bar', ax=axes[1, 1], alpha=0.7)
    axes[1, 1].set_title('Weekday vs Weekend Averages', fontweight='bold')
    axes[1, 1].tick_params(axis='x', rotation=0)
    
    plt.suptitle('Temporal Pattern Analysis', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'temporal_patterns.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] temporal_patterns.png")
    
    return analysis


def outcome_stability_analysis(df):
    """Step 10: Outcome Stability Analysis."""
    print("\n" + "=" * 60)
    print("STEP 10: OUTCOME STABILITY ANALYSIS")
    print("=" * 60)
    
    # Rolling window stability (30-day windows)
    rolling_std = df['Discharge_Effectiveness_Index'].rolling(30, min_periods=5).std()
    stability_score = 1 / rolling_std.replace(0, np.nan)
    df['Outcome_Stability_Score'] = stability_score
    
    # Monthly stability
    monthly_stability = df.groupby('Year_Month').apply(
        lambda x: 1 / x['Discharge_Effectiveness_Index'].std() 
        if x['Discharge_Effectiveness_Index'].std() > 0 else np.nan
    )
    
    overall_dei_std = df['Discharge_Effectiveness_Index'].std()
    overall_stability = 1 / overall_dei_std if overall_dei_std > 0 else np.nan
    
    analysis = {
        'overall_stability_score': round(float(overall_stability), 2) if pd.notna(overall_stability) else None,
        'dei_std': round(float(overall_dei_std), 6),
        'dei_cv': round(float(overall_dei_std / df['Discharge_Effectiveness_Index'].mean() * 100), 2),
        'most_stable_month': str(monthly_stability.idxmax()) if len(monthly_stability.dropna()) > 0 else 'N/A',
        'least_stable_month': str(monthly_stability.idxmin()) if len(monthly_stability.dropna()) > 0 else 'N/A'
    }
    
    print(f"  Overall Stability Score:  {analysis['overall_stability_score']}")
    print(f"  DEI Std Dev:              {analysis['dei_std']}")
    print(f"  DEI CV:                   {analysis['dei_cv']}%")
    print(f"  Most Stable Month:        {analysis['most_stable_month']}")
    print(f"  Least Stable Month:       {analysis['least_stable_month']}")
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    axes[0].plot(df['Date'], rolling_std, color='#FF5722', alpha=0.7)
    axes[0].set_title('Rolling 30-Day DEI Standard Deviation', fontweight='bold')
    axes[0].set_ylabel('Std Dev')
    
    if len(monthly_stability.dropna()) > 0:
        axes[1].bar(range(len(monthly_stability)), monthly_stability.values, color='#4CAF50', alpha=0.7)
        axes[1].set_title('Monthly Outcome Stability Score', fontweight='bold')
        tick_step = max(1, len(monthly_stability) // 12)
        axes[1].set_xticks(range(0, len(monthly_stability), tick_step))
        axes[1].set_xticklabels(monthly_stability.index[::tick_step], rotation=45, ha='right', fontsize=7)
    
    plt.suptitle('Outcome Stability Analysis', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'outcome_stability.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] outcome_stability.png")
    
    return analysis, df


def advanced_analytics(df):
    """Step 11: Advanced Analytics - Trend, Variance, Change Point."""
    print("\n" + "=" * 60)
    print("STEP 11: ADVANCED ANALYTICS")
    print("=" * 60)
    
    results = {}
    
    # -- Trend Analysis (Linear regression on key metrics) --
    numeric_idx = np.arange(len(df))
    trend_cols = ['In_HHS_Care', 'Transfer_Efficiency_Ratio', 'Discharge_Effectiveness_Index']
    
    for col in trend_cols:
        data = df[col].dropna()
        if len(data) > 10:
            idx = np.arange(len(data))
            slope, intercept, r, p, se = stats.linregress(idx, data.values)
            results[f'{col}_trend'] = {
                'slope': round(float(slope), 8),
                'r_squared': round(float(r ** 2), 4),
                'p_value': round(float(p), 6),
                'direction': 'Increasing' if slope > 0 else 'Decreasing'
            }
            print(f"  {col} Trend: slope={slope:.6f}, R^2={r**2:.4f}, dir={results[f'{col}_trend']['direction']}")
    
    # -- Variance Analysis --
    yearly_variance = df.groupby('Year').agg({
        'Apprehended_CBP': 'var',
        'In_HHS_Care': 'var',
        'Transfer_Efficiency_Ratio': 'var'
    }).round(4)
    results['yearly_variance'] = yearly_variance.to_dict()
    print(f"\n  Yearly Variance Analysis:")
    print(yearly_variance.to_string())
    
    # -- Change Point Detection (simple method: rolling mean shift) --
    hhs_care = df['In_HHS_Care'].values
    rolling_mean = pd.Series(hhs_care).rolling(30, min_periods=1).mean()
    mean_diff = rolling_mean.diff().abs()
    threshold = mean_diff.quantile(0.95)
    change_points = df.loc[mean_diff > threshold, 'Date'].tolist()
    results['change_points_count'] = len(change_points)
    if len(change_points) > 0:
        results['change_point_dates'] = [str(d.date()) for d in change_points[:10]]
    
    print(f"\n  Change Points Detected: {len(change_points)}")
    
    # -- Seasonality Analysis --
    monthly_avg = df.groupby('Month')['In_HHS_Care'].mean()
    seasonal_strength = (monthly_avg.max() - monthly_avg.min()) / monthly_avg.mean()
    results['seasonal_strength'] = round(float(seasonal_strength), 4)
    print(f"  Seasonal Strength: {results['seasonal_strength']}")
    
    # -- Performance Stability (rolling CV) --
    rolling_cv = (
        df['In_HHS_Care'].rolling(30, min_periods=5).std() / 
        df['In_HHS_Care'].rolling(30, min_periods=5).mean()
    )
    results['avg_rolling_cv'] = round(float(rolling_cv.mean()), 4) if rolling_cv.mean() == rolling_cv.mean() else None
    
    # Advanced visualization
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Trend overlay
    axes[0, 0].plot(df['Date'], df['In_HHS_Care'], alpha=0.5, color='#2196F3')
    idx = np.arange(len(df))
    slope, intercept, _, _, _ = stats.linregress(idx, df['In_HHS_Care'].fillna(0).values)
    axes[0, 0].plot(df['Date'], intercept + slope * idx, color='red', linewidth=2, label='Trend Line')
    axes[0, 0].set_title('HHS Care Population with Trend', fontweight='bold')
    axes[0, 0].legend()
    
    # Seasonal pattern
    monthly_avg.plot(kind='bar', ax=axes[0, 1], color=COLORS[:12], alpha=0.7)
    axes[0, 1].set_title('Monthly Seasonality (Avg HHS Care)', fontweight='bold')
    axes[0, 1].set_xlabel('Month')
    
    # Rolling CV
    axes[1, 0].plot(df['Date'], rolling_cv, color='#FF5722', alpha=0.7)
    axes[1, 0].set_title('Rolling 30-Day Coefficient of Variation', fontweight='bold')
    axes[1, 0].set_ylabel('CV')
    
    # Cumulative metrics
    axes[1, 1].plot(df['Date'], df['Cumulative_Apprehensions'], label='Cum. Apprehensions', linewidth=2)
    axes[1, 1].plot(df['Date'], df['Cumulative_Transfers'], label='Cum. Transfers', linewidth=2)
    axes[1, 1].plot(df['Date'], df['Cumulative_Discharges'], label='Cum. Discharges', linewidth=2)
    axes[1, 1].set_title('Cumulative Metrics', fontweight='bold')
    axes[1, 1].legend()
    
    plt.suptitle('Advanced Analytics', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'advanced_analytics.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] advanced_analytics.png")
    
    return results


def generate_kpi_summary(df, pipeline, ter_analysis, dei_analysis, pt_analysis, 
                          backlog_analysis, stability_analysis):
    """Generate comprehensive KPI summary."""
    print("\n" + "=" * 60)
    print("KPI SUMMARY DASHBOARD")
    print("=" * 60)
    
    kpi_summary = {
        'Transfer Efficiency Ratio (Mean)': ter_analysis['mean'],
        'Discharge Effectiveness Index (Mean)': dei_analysis['mean'],
        'Pipeline Throughput (Final)': pt_analysis['final_throughput'],
        'Backlog Accumulation Rate (Mean)': backlog_analysis['mean_backlog'],
        'Outcome Stability Score': stability_analysis['overall_stability_score'],
        'Care Load Ratio (Mean)': round(float(df['Care_Load_Ratio'].mean()), 2),
        'Total Apprehensions': pipeline['total_apprehensions'],
        'Total Transfers': pipeline['total_transfers'],
        'Total Discharges': pipeline['total_discharges'],
        'Avg CBP Custody': pipeline['avg_cbp_custody'],
        'Avg HHS Care': pipeline['avg_hhs_care'],
        'Overall Throughput': pipeline['overall_throughput']
    }
    
    for k, v in kpi_summary.items():
        print(f"  {k}: {v}")
    
    return kpi_summary


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def run_analysis():
    """Run the complete analysis pipeline."""
    
    # Load data
    df = load_clean_data()
    
    # Step 3: Feature Engineering
    df_fe = engineer_features(df)
    
    # Step 4: Pipeline Analysis
    pipeline = care_pipeline_analysis(df_fe)
    
    # Step 5: Transfer Efficiency
    ter_analysis = transfer_efficiency_analysis(df_fe)
    
    # Step 6: Discharge Outcome
    dei_analysis = discharge_outcome_analysis(df_fe)
    
    # Step 7: Pipeline Throughput
    pt_analysis = pipeline_throughput_analysis(df_fe)
    
    # Step 8: Backlog Detection
    backlog_analysis = backlog_detection(df_fe)
    
    # Step 9: Temporal Patterns
    temporal_analysis = temporal_pattern_analysis(df_fe)
    
    # Step 10: Outcome Stability
    stability_analysis, df_fe = outcome_stability_analysis(df_fe)
    
    # Step 11: Advanced Analytics
    advanced_results = advanced_analytics(df_fe)
    
    # KPI Summary
    kpi_summary = generate_kpi_summary(
        df_fe, pipeline, ter_analysis, dei_analysis, 
        pt_analysis, backlog_analysis, stability_analysis
    )
    
    # Save engineered dataset
    fe_path = os.path.join(BASE_DIR, 'data', 'engineered')
    os.makedirs(fe_path, exist_ok=True)
    df_fe.to_csv(os.path.join(fe_path, 'uac_engineered.csv'), index=False)
    print(f"\n  [SAVED] Engineered dataset: {os.path.join(fe_path, 'uac_engineered.csv')}")
    
    # Save all analysis results
    all_results = {
        'timestamp': datetime.now().isoformat(),
        'pipeline': pipeline,
        'transfer_efficiency': ter_analysis,
        'discharge_outcome': dei_analysis,
        'pipeline_throughput': pt_analysis,
        'backlog': backlog_analysis,
        'temporal': temporal_analysis,
        'stability': stability_analysis,
        'advanced': advanced_results,
        'kpi_summary': kpi_summary
    }
    
    with open(os.path.join(OUTPUT_DIR, 'analysis_results.json'), 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"  [SAVED] analysis_results.json")
    
    print("\n" + "=" * 80)
    print("ALL ANALYSIS COMPLETE")
    print("=" * 80)
    
    return df_fe, all_results


if __name__ == '__main__':
    df_fe, results = run_analysis()
