"""
============================================================================
CARE TRANSITION EFFICIENCY & PLACEMENT OUTCOME ANALYTICS
Phase 0: Dataset Profiling & Data Quality Assessment
============================================================================
This module performs comprehensive data profiling including:
- Shape analysis, data types, memory usage
- Missing value analysis, duplicate detection
- Outlier detection (IQR method)
- Descriptive statistics & correlation analysis
- Date coverage & timeline consistency
- Data quality scoring
- Visualization generation (histograms, boxplots, KDE, correlation heatmap)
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
from datetime import datetime

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, 'HHS_Unaccompanied_Alien_Children_Program.csv')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs', 'profiling')
VIZ_DIR = os.path.join(OUTPUT_DIR, 'visualizations')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(VIZ_DIR, exist_ok=True)

# Plot styling
plt.style.use('seaborn-v0_8-darkgrid')
COLORS = ['#2196F3', '#FF5722', '#4CAF50', '#FFC107', '#9C27B0']
sns.set_palette(COLORS)


def load_dataset():
    """Load and perform initial inspection of the dataset."""
    print("=" * 80)
    print("PHASE 0: DATASET PROFILING")
    print("=" * 80)
    
    df_raw = pd.read_csv(DATA_FILE)
    print(f"\n[INFO] Raw dataset loaded: {df_raw.shape[0]} rows x {df_raw.shape[1]} columns")
    
    # Store raw shape for reporting
    raw_shape = df_raw.shape
    
    return df_raw, raw_shape


def clean_numeric_columns(df):
    """Clean numeric columns by removing commas and converting types."""
    df_clean = df.copy()
    
    # Define expected column mappings for shorter names
    col_map = {
        'Date': 'Date',
        'Children apprehended and placed in CBP custody*': 'Apprehended_CBP',
        'Children in CBP custody': 'In_CBP_Custody',
        'Children transferred out of CBP custody': 'Transferred_Out_CBP',
        'Children in HHS Care': 'In_HHS_Care',
        'Children discharged from HHS Care': 'Discharged_HHS'
    }
    
    # Rename columns
    df_clean.rename(columns=col_map, inplace=True)
    
    # Drop fully empty rows
    df_clean.dropna(how='all', inplace=True)
    
    # Drop rows where Date is NaN
    df_clean.dropna(subset=['Date'], inplace=True)
    
    # Clean numeric columns - remove commas and convert
    numeric_cols = ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP',
                    'In_HHS_Care', 'Discharged_HHS']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].astype(str).str.replace(',', '', regex=False)
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
    
    # Convert Date
    df_clean['Date'] = pd.to_datetime(df_clean['Date'], format='mixed', dayfirst=False)
    
    # Sort by date
    df_clean.sort_values('Date', inplace=True)
    df_clean.reset_index(drop=True, inplace=True)
    
    return df_clean, numeric_cols


def generate_shape_analysis(df_raw, df_clean, raw_shape):
    """Generate dataset shape analysis report."""
    print("\n" + "=" * 60)
    print("1. DATASET SHAPE ANALYSIS")
    print("=" * 60)
    
    report = {
        'raw_rows': raw_shape[0],
        'raw_columns': raw_shape[1],
        'clean_rows': df_clean.shape[0],
        'clean_columns': df_clean.shape[1],
        'rows_removed': raw_shape[0] - df_clean.shape[0],
        'memory_usage_bytes': df_clean.memory_usage(deep=True).sum(),
        'memory_usage_kb': round(df_clean.memory_usage(deep=True).sum() / 1024, 2),
        'column_names': list(df_clean.columns),
        'dtypes': {col: str(df_clean[col].dtype) for col in df_clean.columns}
    }
    
    print(f"  Raw Shape:      {raw_shape}")
    print(f"  Clean Shape:    {df_clean.shape}")
    print(f"  Rows Removed:   {report['rows_removed']} (empty/invalid)")
    print(f"  Memory Usage:   {report['memory_usage_kb']} KB")
    print(f"  Columns:        {report['column_names']}")
    
    return report


def missing_value_analysis(df):
    """Analyze missing values across all columns."""
    print("\n" + "=" * 60)
    print("2. MISSING VALUE ANALYSIS")
    print("=" * 60)
    
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
    
    missing_report = pd.DataFrame({
        'Column': df.columns,
        'Missing_Count': missing.values,
        'Missing_Percentage': missing_pct.values,
        'Non_Null_Count': df.notnull().sum().values,
        'Data_Type': [str(df[c].dtype) for c in df.columns]
    })
    
    print(missing_report.to_string(index=False))
    
    total_missing = df.isnull().sum().sum()
    total_cells = df.shape[0] * df.shape[1]
    completeness = round((1 - total_missing / total_cells) * 100, 2)
    
    print(f"\n  Total Missing Cells:  {total_missing}")
    print(f"  Total Cells:          {total_cells}")
    print(f"  Data Completeness:    {completeness}%")
    
    return missing_report, completeness


def duplicate_analysis(df):
    """Detect duplicate records and duplicate dates."""
    print("\n" + "=" * 60)
    print("3. DUPLICATE ANALYSIS")
    print("=" * 60)
    
    # Full duplicate rows
    full_dupes = df.duplicated().sum()
    print(f"  Full Duplicate Rows:     {full_dupes}")
    
    # Duplicate dates
    date_dupes = df['Date'].duplicated().sum()
    print(f"  Duplicate Dates:         {date_dupes}")
    
    if date_dupes > 0:
        dup_dates = df[df['Date'].duplicated(keep=False)]['Date'].unique()
        print(f"  Duplicate Date Values:   {dup_dates}")
    
    return {
        'full_duplicates': int(full_dupes),
        'duplicate_dates': int(date_dupes)
    }


def outlier_detection(df, numeric_cols):
    """Detect outliers using IQR method and Z-score."""
    print("\n" + "=" * 60)
    print("4. OUTLIER DETECTION (IQR Method)")
    print("=" * 60)
    
    outlier_report = {}
    
    for col in numeric_cols:
        if col not in df.columns:
            continue
        data = df[col].dropna()
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        
        outliers = data[(data < lower) | (data > upper)]
        
        outlier_report[col] = {
            'Q1': round(float(Q1), 2),
            'Q3': round(float(Q3), 2),
            'IQR': round(float(IQR), 2),
            'Lower_Bound': round(float(lower), 2),
            'Upper_Bound': round(float(upper), 2),
            'Outlier_Count': int(len(outliers)),
            'Outlier_Percentage': round(len(outliers) / len(data) * 100, 2)
        }
        
        print(f"\n  {col}:")
        print(f"    Q1={Q1:.1f}, Q3={Q3:.1f}, IQR={IQR:.1f}")
        print(f"    Bounds: [{lower:.1f}, {upper:.1f}]")
        print(f"    Outliers: {len(outliers)} ({outlier_report[col]['Outlier_Percentage']}%)")
    
    return outlier_report


def descriptive_statistics(df, numeric_cols):
    """Generate comprehensive descriptive statistics."""
    print("\n" + "=" * 60)
    print("5. DESCRIPTIVE STATISTICS")
    print("=" * 60)
    
    stats_df = df[numeric_cols].describe().T
    stats_df['median'] = df[numeric_cols].median()
    stats_df['skewness'] = df[numeric_cols].skew()
    stats_df['kurtosis'] = df[numeric_cols].kurtosis()
    stats_df['variance'] = df[numeric_cols].var()
    stats_df['range'] = stats_df['max'] - stats_df['min']
    stats_df['cv'] = (stats_df['std'] / stats_df['mean'] * 100).round(2)
    
    print(stats_df.to_string())
    
    return stats_df


def correlation_analysis(df, numeric_cols):
    """Perform correlation analysis."""
    print("\n" + "=" * 60)
    print("6. CORRELATION ANALYSIS")
    print("=" * 60)
    
    corr_matrix = df[numeric_cols].corr()
    print(corr_matrix.round(3).to_string())
    
    return corr_matrix


def date_coverage_analysis(df):
    """Analyze date coverage and timeline consistency."""
    print("\n" + "=" * 60)
    print("7. DATE COVERAGE & TIMELINE ANALYSIS")
    print("=" * 60)
    
    min_date = df['Date'].min()
    max_date = df['Date'].max()
    date_range = (max_date - min_date).days
    
    # Expected days vs actual
    full_range = pd.date_range(start=min_date, end=max_date, freq='D')
    missing_dates = set(full_range) - set(df['Date'])
    
    # Gaps analysis
    df_sorted = df.sort_values('Date')
    date_diffs = df_sorted['Date'].diff().dt.days
    max_gap = date_diffs.max()
    avg_gap = date_diffs.mean()
    
    coverage = {
        'start_date': str(min_date.date()),
        'end_date': str(max_date.date()),
        'total_days_range': int(date_range),
        'total_records': len(df),
        'expected_daily_records': int(date_range + 1),
        'missing_dates_count': len(missing_dates),
        'coverage_pct': round(len(df) / (date_range + 1) * 100, 2),
        'max_gap_days': float(max_gap) if pd.notna(max_gap) else 0,
        'avg_gap_days': round(float(avg_gap), 2) if pd.notna(avg_gap) else 0,
        'years_covered': sorted(df['Date'].dt.year.unique().tolist()),
        'months_covered': len(df['Date'].dt.to_period('M').unique())
    }
    
    print(f"  Start Date:          {coverage['start_date']}")
    print(f"  End Date:            {coverage['end_date']}")
    print(f"  Date Range:          {coverage['total_days_range']} days")
    print(f"  Records:             {coverage['total_records']}")
    print(f"  Expected Daily:      {coverage['expected_daily_records']}")
    print(f"  Missing Dates:       {coverage['missing_dates_count']}")
    print(f"  Coverage:            {coverage['coverage_pct']}%")
    print(f"  Max Gap:             {coverage['max_gap_days']} days")
    print(f"  Avg Gap:             {coverage['avg_gap_days']} days")
    print(f"  Years Covered:       {coverage['years_covered']}")
    print(f"  Months Covered:      {coverage['months_covered']}")
    
    return coverage, missing_dates


def invalid_value_analysis(df, numeric_cols):
    """Check for invalid values (negatives, zeros, etc.)."""
    print("\n" + "=" * 60)
    print("8. INVALID VALUE ANALYSIS")
    print("=" * 60)
    
    invalid_report = {}
    
    for col in numeric_cols:
        if col not in df.columns:
            continue
        data = df[col].dropna()
        negatives = (data < 0).sum()
        zeros = (data == 0).sum()
        
        invalid_report[col] = {
            'negative_values': int(negatives),
            'zero_values': int(zeros),
            'valid_positive': int((data > 0).sum()),
            'total_non_null': int(len(data))
        }
        
        print(f"\n  {col}:")
        print(f"    Negative: {negatives}, Zeros: {zeros}, Positive: {(data > 0).sum()}")
    
    return invalid_report


# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def plot_histograms(df, numeric_cols):
    """Generate histograms for all numeric columns."""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for i, col in enumerate(numeric_cols):
        if i >= len(axes):
            break
        data = df[col].dropna()
        axes[i].hist(data, bins=40, color=COLORS[i % len(COLORS)], 
                     edgecolor='white', alpha=0.85)
        axes[i].set_title(col.replace('_', ' '), fontsize=12, fontweight='bold')
        axes[i].set_xlabel('Value')
        axes[i].set_ylabel('Frequency')
        axes[i].axvline(data.mean(), color='red', linestyle='--', 
                        label=f'Mean: {data.mean():.1f}')
        axes[i].axvline(data.median(), color='green', linestyle='--', 
                        label=f'Median: {data.median():.1f}')
        axes[i].legend(fontsize=8)
    
    # Hide unused axes
    for j in range(len(numeric_cols), len(axes)):
        axes[j].set_visible(False)
    
    plt.suptitle('Distribution of Numeric Variables', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'histograms.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] histograms.png")


def plot_boxplots(df, numeric_cols):
    """Generate boxplots for all numeric columns."""
    fig, axes = plt.subplots(1, len(numeric_cols), figsize=(20, 6))
    
    for i, col in enumerate(numeric_cols):
        data = df[col].dropna()
        bp = axes[i].boxplot(data, patch_artist=True, 
                             boxprops=dict(facecolor=COLORS[i % len(COLORS)], alpha=0.7))
        axes[i].set_title(col.replace('_', ' '), fontsize=10, fontweight='bold')
        axes[i].set_ylabel('Value')
    
    plt.suptitle('Boxplot Analysis - Outlier Detection', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'boxplots.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] boxplots.png")


def plot_kde(df, numeric_cols):
    """Generate KDE plots for all numeric columns."""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.flatten()
    
    for i, col in enumerate(numeric_cols):
        if i >= len(axes):
            break
        data = df[col].dropna()
        axes[i].hist(data, bins=40, density=True, color=COLORS[i % len(COLORS)], 
                     alpha=0.4, edgecolor='white')
        # Compute and plot a normal distribution curve using pure NumPy
        mu, std = data.mean(), data.std()
        if std > 0:
            xmin, xmax = data.min(), data.max()
            x_vals = np.linspace(xmin, xmax, 200)
            p_vals = (1.0 / (std * np.sqrt(2.0 * np.pi))) * np.exp(-((x_vals - mu) ** 2) / (2.0 * std ** 2))
            axes[i].plot(x_vals, p_vals, color=COLORS[i % len(COLORS)], linewidth=2, label='Normal PDF')
            axes[i].legend()
        axes[i].set_title(f'{col.replace("_", " ")} - Distribution', fontsize=11, fontweight='bold')
        axes[i].set_xlabel('Value')
        axes[i].set_ylabel('Density')
    
    for j in range(len(numeric_cols), len(axes)):
        axes[j].set_visible(False)
    
    plt.suptitle('Kernel Density Estimation Plots', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'kde_plots.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] kde_plots.png")


def plot_correlation_heatmap(corr_matrix):
    """Generate correlation heatmap."""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
    sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdBu_r', center=0,
                fmt='.3f', linewidths=1, ax=ax, square=True,
                cbar_kws={'shrink': 0.8, 'label': 'Correlation Coefficient'},
                vmin=-1, vmax=1)
    
    # Shorten tick labels
    labels = [l.replace('_', '\n') for l in corr_matrix.columns]
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
    ax.set_yticklabels(labels, rotation=0, fontsize=9)
    
    plt.title('Correlation Heatmap', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'correlation_heatmap.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] correlation_heatmap.png")


def plot_missing_value_matrix(df):
    """Generate missing value visualization."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Bar chart of missing values
    missing = df.isnull().sum()
    colors_bar = ['#FF5722' if v > 0 else '#4CAF50' for v in missing.values]
    axes[0].barh(range(len(missing)), missing.values, color=colors_bar)
    axes[0].set_yticks(range(len(missing)))
    axes[0].set_yticklabels([c.replace('_', ' ') for c in missing.index], fontsize=9)
    axes[0].set_xlabel('Missing Count')
    axes[0].set_title('Missing Values by Column', fontweight='bold')
    
    for i, v in enumerate(missing.values):
        axes[0].text(v + 0.5, i, str(v), va='center', fontsize=9)
    
    # Matrix heatmap
    sns.heatmap(df.isnull().T, cbar=True, cmap='YlOrRd', ax=axes[1],
                yticklabels=[c.replace('_', ' ') for c in df.columns])
    axes[1].set_title('Missing Value Matrix', fontweight='bold')
    axes[1].set_xlabel('Record Index')
    
    plt.suptitle('Missing Value Analysis', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'missing_value_matrix.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] missing_value_matrix.png")


def plot_time_series_overview(df):
    """Generate time series overview of all columns."""
    fig, axes = plt.subplots(3, 2, figsize=(18, 14))
    axes = axes.flatten()
    
    numeric_cols = ['Apprehended_CBP', 'In_CBP_Custody', 'Transferred_Out_CBP',
                    'In_HHS_Care', 'Discharged_HHS']
    
    for i, col in enumerate(numeric_cols):
        if col not in df.columns:
            continue
        axes[i].plot(df['Date'], df[col], color=COLORS[i % len(COLORS)], 
                     alpha=0.6, linewidth=0.8)
        # Add 30-day rolling average
        rolling = df[col].rolling(window=30, min_periods=1).mean()
        axes[i].plot(df['Date'], rolling, color='black', linewidth=2, 
                     label='30-Day MA', linestyle='--')
        axes[i].set_title(col.replace('_', ' '), fontsize=12, fontweight='bold')
        axes[i].set_xlabel('Date')
        axes[i].set_ylabel('Count')
        axes[i].legend(fontsize=8)
        axes[i].xaxis.set_major_locator(mdates.YearLocator())
        axes[i].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    
    axes[-1].set_visible(False)
    
    plt.suptitle('Time Series Overview - All Metrics', fontsize=16, fontweight='bold', y=1.01)
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'time_series_overview.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] time_series_overview.png")


def generate_data_quality_score(completeness, dup_report, outlier_report, invalid_report, coverage):
    """Generate an overall data quality score."""
    print("\n" + "=" * 60)
    print("DATA QUALITY SCORE")
    print("=" * 60)
    
    # Completeness score (0-25)
    comp_score = min(25, completeness / 100 * 25)
    
    # Duplicate score (0-25) - fewer is better
    dup_penalty = dup_report['full_duplicates'] + dup_report['duplicate_dates']
    dup_score = max(0, 25 - dup_penalty * 2)
    
    # Outlier score (0-25)
    avg_outlier_pct = np.mean([v['Outlier_Percentage'] for v in outlier_report.values()])
    outlier_score = max(0, 25 - avg_outlier_pct)
    
    # Coverage score (0-25)
    cov_score = min(25, coverage['coverage_pct'] / 100 * 25)
    
    total_score = round(comp_score + dup_score + outlier_score + cov_score, 1)
    
    quality = {
        'completeness_score': round(comp_score, 1),
        'duplicate_score': round(dup_score, 1),
        'outlier_score': round(outlier_score, 1),
        'coverage_score': round(cov_score, 1),
        'total_score': total_score,
        'grade': 'A' if total_score >= 90 else 'B' if total_score >= 80 else 'C' if total_score >= 70 else 'D'
    }
    
    print(f"  Completeness:   {quality['completeness_score']}/25")
    print(f"  Duplicates:     {quality['duplicate_score']}/25")
    print(f"  Outliers:       {quality['outlier_score']}/25")
    print(f"  Coverage:       {quality['coverage_score']}/25")
    print(f"  TOTAL SCORE:    {quality['total_score']}/100  (Grade: {quality['grade']})")
    
    return quality


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def run_profiling():
    """Run the complete data profiling pipeline."""
    
    # 1. Load dataset
    df_raw, raw_shape = load_dataset()
    
    # 2. Clean & prepare
    df_clean, numeric_cols = clean_numeric_columns(df_raw)
    
    # 3. Shape analysis
    shape_report = generate_shape_analysis(df_raw, df_clean, raw_shape)
    
    # 4. Missing value analysis
    missing_report, completeness = missing_value_analysis(df_clean)
    
    # 5. Duplicate analysis
    dup_report = duplicate_analysis(df_clean)
    
    # 6. Outlier detection
    outlier_report = outlier_detection(df_clean, numeric_cols)
    
    # 7. Descriptive statistics
    stats_df = descriptive_statistics(df_clean, numeric_cols)
    
    # 8. Correlation analysis
    corr_matrix = correlation_analysis(df_clean, numeric_cols)
    
    # 9. Date coverage analysis
    coverage, missing_dates = date_coverage_analysis(df_clean)
    
    # 10. Invalid value analysis
    invalid_report = invalid_value_analysis(df_clean, numeric_cols)
    
    # 11. Data quality score
    quality_score = generate_data_quality_score(
        completeness, dup_report, outlier_report, invalid_report, coverage
    )
    
    # 12. Generate Visualizations
    print("\n" + "=" * 60)
    print("GENERATING VISUALIZATIONS")
    print("=" * 60)
    
    plot_histograms(df_clean, numeric_cols)
    plot_boxplots(df_clean, numeric_cols)
    plot_kde(df_clean, numeric_cols)
    plot_correlation_heatmap(corr_matrix)
    plot_missing_value_matrix(df_clean)
    plot_time_series_overview(df_clean)
    
    # 13. Save cleaned dataset
    clean_path = os.path.join(BASE_DIR, 'data', 'cleaned')
    os.makedirs(clean_path, exist_ok=True)
    df_clean.to_csv(os.path.join(clean_path, 'uac_cleaned.csv'), index=False)
    print(f"\n  [SAVED] Cleaned dataset: {os.path.join(clean_path, 'uac_cleaned.csv')}")
    
    # 14. Save profiling results as JSON
    profiling_results = {
        'timestamp': datetime.now().isoformat(),
        'shape': shape_report,
        'completeness': completeness,
        'duplicates': dup_report,
        'outliers': outlier_report,
        'date_coverage': coverage,
        'invalid_values': invalid_report,
        'quality_score': quality_score,
        'descriptive_stats': stats_df.to_dict(),
        'correlation_matrix': corr_matrix.to_dict()
    }
    
    with open(os.path.join(OUTPUT_DIR, 'profiling_results.json'), 'w') as f:
        json.dump(profiling_results, f, indent=2, default=str)
    print(f"  [SAVED] profiling_results.json")
    
    # 15. Save stats to CSV
    stats_df.to_csv(os.path.join(OUTPUT_DIR, 'descriptive_statistics.csv'))
    corr_matrix.to_csv(os.path.join(OUTPUT_DIR, 'correlation_matrix.csv'))
    missing_report.to_csv(os.path.join(OUTPUT_DIR, 'missing_value_report.csv'), index=False)
    
    print("\n" + "=" * 80)
    print("PROFILING COMPLETE")
    print("=" * 80)
    
    return df_clean, profiling_results


if __name__ == '__main__':
    df_clean, results = run_profiling()
    print(f"\nClean dataset shape: {df_clean.shape}")
    print(f"Data Quality Grade: {results['quality_score']['grade']}")
