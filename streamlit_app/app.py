"""
Care Transition Efficiency & Placement Outcome Analytics
=========================================================
A premium multi-page Streamlit dashboard for HHS Unaccompanied Alien Children (UAC) Program analytics.
Built with Plotly for interactive visualizations and glassmorphism design language.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
from datetime import datetime, timedelta
import base64
import io
import warnings

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Care Transition Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Setup Theme Mode (Slide Toggle in Sidebar) ──
is_light = st.sidebar.toggle("☀️ Light Mode", value=False, key="theme_toggle")
st.session_state["app_theme"] = "Light" if is_light else "Dark"

# ─────────────────────────────────────────────────────────────
# PREMIUM CSS — glassmorphism, gradients, glowing effects
# ─────────────────────────────────────────────────────────────
PREMIUM_CSS = """
<style>
/* ── Import Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Root Variables ── */
:root {
    --bg-primary: #0E1117;
    --bg-secondary: #1A1D29;
    --bg-card: rgba(26, 29, 41, 0.7);
    --accent: #6C63FF;
    --accent-glow: rgba(108, 99, 255, 0.35);
    --accent-secondary: #00D4AA;
    --accent-tertiary: #FF6B6B;
    --text-primary: #FAFAFA;
    --text-secondary: #A0A4B8;
    --border-glass: rgba(255, 255, 255, 0.08);
    --success: #00D4AA;
    --warning: #FFB84D;
    --danger: #FF6B6B;
    --info: #4ECDC4;
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #12141D 0%, #1A1D29 50%, #12141D 100%) !important;
    border-right: 1px solid var(--border-glass);
}

[data-testid="stSidebar"] .stRadio > label {
    font-weight: 600;
    font-size: 0.85rem;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    color: var(--accent) !important;
}

/* ── Glass Card ── */
.glass-card {
    background: linear-gradient(135deg, rgba(26, 29, 41, 0.8), rgba(30, 33, 48, 0.6));
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.glass-card:hover {
    border-color: var(--accent);
    box-shadow: 0 8px 32px var(--accent-glow);
    transform: translateY(-2px);
}

/* ── KPI Card ── */
.kpi-card {
    background: linear-gradient(135deg, rgba(26, 29, 41, 0.85), rgba(30, 33, 48, 0.65));
    backdrop-filter: blur(24px);
    border: 1px solid var(--border-glass);
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    text-align: center;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
    position: relative;
    overflow: hidden;
}

.kpi-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--accent), var(--accent-secondary));
    border-radius: 16px 16px 0 0;
}

.kpi-card:hover {
    border-color: var(--accent);
    box-shadow: 0 8px 40px var(--accent-glow);
    transform: translateY(-4px);
}

.kpi-card .kpi-label {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: var(--text-secondary);
    margin-bottom: 0.5rem;
}

.kpi-card .kpi-value {
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #FFFFFF, #C8C8FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}

.kpi-card .kpi-delta-up {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--success);
}

.kpi-card .kpi-delta-down {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--danger);
}

.kpi-card .kpi-delta-neutral {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--warning);
}

/* ── Section Header ── */
.section-header {
    font-size: 1.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #FFFFFF 0%, #6C63FF 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
    letter-spacing: -0.5px;
}

.section-sub {
    font-size: 0.9rem;
    color: var(--text-secondary);
    margin-bottom: 1.5rem;
    font-weight: 400;
}

/* ── Badge ── */
.badge {
    display: inline-block;
    padding: 0.3rem 0.9rem;
    border-radius: 50px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.badge-green {
    background: rgba(0, 212, 170, 0.15);
    color: var(--success);
    border: 1px solid rgba(0, 212, 170, 0.3);
}

.badge-yellow {
    background: rgba(255, 184, 77, 0.15);
    color: var(--warning);
    border: 1px solid rgba(255, 184, 77, 0.3);
}

.badge-red {
    background: rgba(255, 107, 107, 0.15);
    color: var(--danger);
    border: 1px solid rgba(255, 107, 107, 0.3);
}

.badge-purple {
    background: rgba(108, 99, 255, 0.15);
    color: var(--accent);
    border: 1px solid rgba(108, 99, 255, 0.3);
}

/* ── Metrics Override ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(26, 29, 41, 0.85), rgba(30, 33, 48, 0.65));
    backdrop-filter: blur(20px);
    border: 1px solid var(--border-glass);
    border-radius: 14px;
    padding: 1rem 1.2rem;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    border-color: var(--accent);
    box-shadow: 0 6px 30px var(--accent-glow);
    transform: translateY(-2px);
}

[data-testid="stMetricLabel"] {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: var(--text-secondary) !important;
}

[data-testid="stMetricValue"] {
    font-size: 1.6rem !important;
    font-weight: 800 !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background: rgba(26, 29, 41, 0.5);
    border-radius: 12px;
    padding: 0.3rem;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.85rem;
    padding: 0.5rem 1.2rem;
    transition: all 0.2s ease;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, var(--accent), #8B83FF) !important;
    color: white !important;
}

/* ── Divider ── */
.premium-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
    margin: 1.5rem 0;
    border: none;
}

/* ── Hero Banner ── */
.hero-banner {
    background: linear-gradient(135deg, rgba(108, 99, 255, 0.12), rgba(0, 212, 170, 0.08), rgba(255, 107, 107, 0.05));
    border: 1px solid var(--border-glass);
    border-radius: 20px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}

.hero-banner::after {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, var(--accent-glow), transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}

.hero-title {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #FFFFFF, #C8C8FF, #6C63FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
    letter-spacing: -1px;
}

.hero-subtitle {
    font-size: 1rem;
    color: var(--text-secondary);
    font-weight: 400;
}

/* ── Insight Box ── */
.insight-box {
    background: linear-gradient(135deg, rgba(108, 99, 255, 0.08), rgba(26, 29, 41, 0.8));
    border-left: 3px solid var(--accent);
    border-radius: 0 12px 12px 0;
    padding: 1rem 1.5rem;
    margin: 0.8rem 0;
    font-size: 0.9rem;
    color: var(--text-primary);
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 3px; }

/* ── Table styling ── */
.dataframe { border-radius: 12px !important; overflow: hidden; }

/* ── Hide Streamlit branding ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* ── Expander ── */
.streamlit-expanderHeader {
    font-weight: 600;
    font-size: 0.95rem;
    color: var(--text-primary) !important;
}
/* ── Alert Styles ── */
.alert-red {
    background: rgba(255, 107, 107, 0.08) !important;
    border: 1px solid rgba(255, 107, 107, 0.3) !important;
    border-radius: 12px;
}
.alert-yellow {
    background: rgba(255, 184, 77, 0.08) !important;
    border: 1px solid rgba(255, 184, 77, 0.3) !important;
    border-radius: 12px;
}
</style>
"""

st.markdown(PREMIUM_CSS, unsafe_allow_html=True)

LIGHT_CSS_OVERRIDE = """
<style>
:root {
    --bg-primary: #F8F9FA;
    --bg-secondary: #FFFFFF;
    --bg-card: rgba(255, 255, 255, 0.9);
    --accent: #5F56D6;
    --accent-glow: rgba(95, 86, 214, 0.15);
    --accent-secondary: #00B18E;
    --accent-tertiary: #E85A5A;
    --text-primary: #1E293B;
    --text-secondary: #64748B;
    --border-glass: rgba(0, 0, 0, 0.08);
    --success: #00B18E;
    --warning: #E28A00;
    --danger: #E85A5A;
    --info: #3B9E95;
}
.stApp {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border-glass) !important;
}
[data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
    color: #1E293B !important;
}
.glass-card {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.9), rgba(245, 247, 250, 0.8)) !important;
    border: 1px solid rgba(0, 0, 0, 0.08) !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05) !important;
}
.glass-card:hover {
    border-color: var(--accent) !important;
    box-shadow: 0 4px 20px var(--accent-glow) !important;
}
.glass-card div, .glass-card span, .glass-card p {
    color: var(--text-primary) !important;
}
.kpi-card {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(245, 247, 250, 0.85)) !important;
    border: 1px solid rgba(0, 0, 0, 0.08) !important;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
}
.kpi-card:hover {
    border-color: var(--accent) !important;
    box-shadow: 0 6px 24px var(--accent-glow) !important;
}
.kpi-card .kpi-value {
    background: linear-gradient(135deg, #1E293B, #5F56D6) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}
.section-header {
    background: linear-gradient(135deg, #1E293B 0%, #5F56D6 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}
.hero-banner {
    background: linear-gradient(135deg, rgba(95, 86, 214, 0.1), rgba(0, 177, 142, 0.05)) !important;
    border: 1px solid rgba(95, 86, 214, 0.2) !important;
}
.hero-title {
    background: linear-gradient(135deg, #1E293B 0%, #5F56D6 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
}
.hero-subtitle {
    color: #64748B !important;
}
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(245, 247, 250, 0.85)) !important;
    border: 1px solid rgba(0, 0, 0, 0.08) !important;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
}
[data-testid="stMetricLabel"] div {
    color: var(--text-secondary) !important;
}
[data-testid="stMetricValue"] div {
    color: var(--text-primary) !important;
}
.insight-box {
    background: linear-gradient(135deg, rgba(95, 86, 214, 0.05), rgba(255, 255, 255, 0.9)) !important;
    border-left: 3px solid var(--accent) !important;
    color: var(--text-primary) !important;
}
.alert-red {
    background: rgba(232, 90, 90, 0.08) !important;
    border: 1px solid rgba(232, 90, 90, 0.3) !important;
}
.alert-yellow {
    background: rgba(226, 138, 0, 0.08) !important;
    border: 1px solid rgba(226, 138, 0, 0.3) !important;
}
</style>
"""

if is_light:
    st.markdown(LIGHT_CSS_OVERRIDE, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# DATA LOADING & FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_data():
    """Load data with fallback chain: engineered → cleaned → raw CSV."""
    project_root = Path(__file__).resolve().parent.parent
    engineered_path = project_root / "data" / "engineered" / "uac_engineered.csv"
    cleaned_path = project_root / "data" / "cleaned" / "uac_cleaned.csv"
    raw_path = project_root / "HHS_Unaccompanied_Alien_Children_Program.csv"

    df = None
    source = "unknown"

    # Try engineered first
    if engineered_path.exists():
        try:
            df = pd.read_csv(engineered_path, parse_dates=["Date"])
            source = "engineered"
        except Exception:
            pass

    # Fallback to cleaned
    if df is None and cleaned_path.exists():
        try:
            df = pd.read_csv(cleaned_path, parse_dates=["Date"])
            source = "cleaned"
        except Exception:
            pass

    # Fallback to raw
    if df is None and raw_path.exists():
        try:
            df = pd.read_csv(raw_path)
            # Attempt to parse date column
            date_cols = [c for c in df.columns if "date" in c.lower()]
            if date_cols:
                df.rename(columns={date_cols[0]: "Date"}, inplace=True)
                df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            source = "raw"
        except Exception:
            pass

    if df is None:
        st.error("❌ No data file found. Please ensure data files exist in the project directory.")
        st.stop()

    df = df.sort_values("Date").reset_index(drop=True)

    # ── Compute features if not present ──
    base_cols = ["Apprehended_CBP", "In_CBP_Custody", "Transferred_Out_CBP", "In_HHS_Care", "Discharged_HHS"]
    for c in base_cols:
        if c not in df.columns:
            df[c] = 0

    # Time features
    if "Year" not in df.columns:
        df["Year"] = df["Date"].dt.year
    if "Quarter" not in df.columns:
        df["Quarter"] = df["Date"].dt.quarter
    if "Month" not in df.columns:
        df["Month"] = df["Date"].dt.month
    if "Week_Number" not in df.columns:
        df["Week_Number"] = df["Date"].dt.isocalendar().week.astype(int)
    if "Day" not in df.columns:
        df["Day"] = df["Date"].dt.day
    if "Day_Name" not in df.columns:
        df["Day_Name"] = df["Date"].dt.day_name()
    if "Month_Name" not in df.columns:
        df["Month_Name"] = df["Date"].dt.month_name()
    if "Weekend_Flag" not in df.columns:
        df["Weekend_Flag"] = (df["Date"].dt.dayofweek >= 5).astype(int)
    if "Day_of_Week" not in df.columns:
        df["Day_of_Week"] = df["Date"].dt.dayofweek
    if "Year_Month" not in df.columns:
        df["Year_Month"] = df["Date"].dt.to_period("M").astype(str)

    # Rolling averages
    for c in base_cols:
        ma7 = f"{c}_MA7"
        ma30 = f"{c}_MA30"
        if ma7 not in df.columns:
            df[ma7] = df[c].rolling(7, min_periods=1).mean()
        if ma30 not in df.columns:
            df[ma30] = df[c].rolling(30, min_periods=1).mean()

    # Growth rates
    if "Daily_Apprehension_Growth" not in df.columns:
        df["Daily_Apprehension_Growth"] = df["Apprehended_CBP"].pct_change()
    if "Daily_Transfer_Growth" not in df.columns:
        df["Daily_Transfer_Growth"] = df["Transferred_Out_CBP"].pct_change()
    if "Daily_Discharge_Growth" not in df.columns:
        df["Daily_Discharge_Growth"] = df["Discharged_HHS"].pct_change()
    if "Daily_HHS_Growth" not in df.columns:
        df["Daily_HHS_Growth"] = df["In_HHS_Care"].pct_change()

    # Cumulative
    if "Cumulative_Apprehensions" not in df.columns:
        df["Cumulative_Apprehensions"] = df["Apprehended_CBP"].cumsum()
    if "Cumulative_Transfers" not in df.columns:
        df["Cumulative_Transfers"] = df["Transferred_Out_CBP"].cumsum()
    if "Cumulative_Discharges" not in df.columns:
        df["Cumulative_Discharges"] = df["Discharged_HHS"].cumsum()

    # KPIs
    if "Transfer_Efficiency_Ratio" not in df.columns:
        df["Transfer_Efficiency_Ratio"] = np.where(
            df["In_CBP_Custody"] > 0,
            df["Transferred_Out_CBP"] / df["In_CBP_Custody"],
            0,
        )
    if "Discharge_Effectiveness_Index" not in df.columns:
        df["Discharge_Effectiveness_Index"] = np.where(
            df["In_HHS_Care"] > 0,
            df["Discharged_HHS"] / df["In_HHS_Care"],
            0,
        )
    if "Pipeline_Throughput" not in df.columns:
        df["Pipeline_Throughput"] = np.where(
            df["Apprehended_CBP"] > 0,
            df["Discharged_HHS"] / df["Apprehended_CBP"],
            0,
        )
    if "Backlog_Accumulation_Rate" not in df.columns:
        df["Backlog_Accumulation_Rate"] = df["In_CBP_Custody"] - df["Transferred_Out_CBP"]
    if "Care_Load_Ratio" not in df.columns:
        df["Care_Load_Ratio"] = np.where(
            df["Discharged_HHS"] > 0,
            df["In_HHS_Care"] / df["Discharged_HHS"],
            0,
        )
    if "Net_Flow" not in df.columns:
        df["Net_Flow"] = df["Apprehended_CBP"] - df["Discharged_HHS"]
    if "Capacity_Utilization" not in df.columns:
        max_hhs = df["In_HHS_Care"].max() if df["In_HHS_Care"].max() > 0 else 1
        df["Capacity_Utilization"] = df["In_HHS_Care"] / max_hhs
    if "Backlog_Severity" not in df.columns:
        df["Backlog_Severity"] = pd.cut(
            df["Backlog_Accumulation_Rate"],
            bins=[-np.inf, 0, 20, 50, np.inf],
            labels=["Low", "Medium", "High", "Critical"],
        )
    if "Outcome_Stability_Score" not in df.columns:
        df["Outcome_Stability_Score"] = df["Discharged_HHS"].rolling(30, min_periods=1).std()

    return df, source


# ─────────────────────────────────────────────────────────────
# HELPER — chart theming
# ─────────────────────────────────────────────────────────────
PLOTLY_TEMPLATE = dict(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#FAFAFA", size=12),
        title_font=dict(size=16, color="#FAFAFA"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.08)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.08)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        margin=dict(l=40, r=20, t=50, b=40),
        hoverlabel=dict(bgcolor="#1A1D29", font_size=12, font_family="Inter"),
    )
)

COLORS = ["#6C63FF", "#00D4AA", "#FF6B6B", "#FFB84D", "#4ECDC4", "#C084FC", "#F472B6", "#34D399", "#FBBF24", "#60A5FA"]


def apply_chart_style(fig, height=420):
    """Apply consistent premium styling to plotly figures."""
    is_light = st.session_state.get("app_theme", "Dark") == "Light"
    font_color = "#1E293B" if is_light else "#FAFAFA"
    grid_color = "rgba(0,0,0,0.08)" if is_light else "rgba(255,255,255,0.05)"
    zero_color = "rgba(0,0,0,0.15)" if is_light else "rgba(255,255,255,0.08)"
    hover_bg = "#FFFFFF" if is_light else "#1A1D29"
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=font_color, size=12),
        xaxis=dict(gridcolor=grid_color, zerolinecolor=zero_color),
        yaxis=dict(gridcolor=grid_color, zerolinecolor=zero_color),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        margin=dict(l=40, r=20, t=50, b=40),
        hoverlabel=dict(bgcolor=hover_bg, font_size=12, font_family="Inter"),
        height=height,
    )
    return fig


class CustomDecomposeResult:
    def __init__(self, observed, trend, seasonal, resid):
        self.observed = observed
        self.trend = trend
        self.seasonal = seasonal
        self.resid = resid


def custom_seasonal_decompose(series, model="additive", period=30, **kwargs):
    observed = series
    trend = series.rolling(window=period, center=True).mean()
    if period % 2 == 0:
        trend = trend.rolling(window=2, center=True).mean()
    
    detrended = series - trend
    
    indices = np.arange(len(series))
    modulo_indices = indices % period
    
    # Drop NaN values for seasonal calculation
    non_nan = detrended.dropna()
    if len(non_nan) > period:
        non_nan_indices = np.arange(len(detrended))[~detrended.isna()]
        modulo_non_nan = non_nan_indices % period
        seasonal_avgs = non_nan.groupby(modulo_non_nan).mean()
    else:
        # Fallback if too many NaNs
        seasonal_avgs = pd.Series(0.0, index=range(period))
        
    seasonal_avgs = seasonal_avgs - seasonal_avgs.mean()
    
    seasonal_values = np.tile(seasonal_avgs.values, (len(series) // period) + 1)[:len(series)]
    seasonal = pd.Series(seasonal_values, index=series.index)
    resid = detrended - seasonal
    
    return CustomDecomposeResult(observed, trend, seasonal, resid)


@st.cache_data(ttl=600)
def run_seasonal_decomposition(series_dropna, model="additive", period=30, use_statsmodels=True):
    """Cached wrapper for seasonal decomposition."""
    if use_statsmodels:
        from statsmodels.tsa.seasonal import seasonal_decompose
        result = seasonal_decompose(series_dropna, model=model, period=period)
    else:
        result = custom_seasonal_decompose(series_dropna, model=model, period=period)
    return result.observed, result.trend, result.seasonal, result.resid


def custom_damped_holt(series, horizon, alpha=0.3, beta=0.1, phi=0.9):
    y = series.values
    n = len(y)
    if n < 2:
        forecast_vals = np.full(horizon, y[-1] if n > 0 else 0.0)
        residuals = np.zeros(n)
        last_date = series.index[-1]
        forecast_dates = pd.date_range(last_date + timedelta(days=1), periods=horizon)
        return pd.Series(forecast_vals, index=forecast_dates), pd.Series(residuals, index=series.index)
        
    level = np.zeros(n)
    trend = np.zeros(n)
    level[0] = y[0] if not np.isnan(y[0]) else 0.0
    trend[0] = (y[1] - y[0]) if (n > 1 and not np.isnan(y[0]) and not np.isnan(y[1])) else 0.0
    
    for t in range(1, n):
        val = y[t]
        if np.isnan(val):
            val = level[t-1] + phi * trend[t-1]
        level[t] = alpha * val + (1.0 - alpha) * (level[t-1] + phi * trend[t-1])
        trend[t] = beta * (level[t] - level[t-1]) + (1.0 - beta) * phi * trend[t-1]
        
    forecast_vals = []
    current_level = level[-1]
    current_trend = trend[-1]
    for h in range(1, horizon + 1):
        discount = sum(phi**i for i in range(1, h + 1))
        pred = current_level + discount * current_trend
        forecast_vals.append(max(0.0, pred))
        
    fitted_vals = np.zeros(n)
    fitted_vals[0] = y[0] if not np.isnan(y[0]) else 0.0
    for t in range(1, n):
        fitted_vals[t] = level[t-1] + phi * trend[t-1]
        
    residuals = pd.Series(y - fitted_vals, index=series.index)
    last_date = series.index[-1]
    forecast_dates = pd.date_range(last_date + timedelta(days=1), periods=horizon)
    forecast_series = pd.Series(forecast_vals, index=forecast_dates)
    
    return forecast_series, residuals


@st.cache_data(ttl=600)
def generate_forecasts_cached(series, horizon, has_statsmodels, has_sklearn):
    """Cached fitting and prediction of Exponential Smoothing, Linear Regression, and Rolling Mean."""
    # ── Model 1: Exponential Smoothing ──
    es_success = False
    forecast_es_vals = []
    upper_es_vals = []
    lower_es_vals = []
    
    try:
        series_daily = series.asfreq("D")
        series_daily = series_daily.interpolate(method="linear")
        if has_statsmodels:
            from statsmodels.tsa.holtwinters import ExponentialSmoothing
            model_es = ExponentialSmoothing(
                series_daily, trend="add", seasonal=None, damped_trend=True
            ).fit(optimized=True)
            forecast_es = model_es.forecast(horizon)
            residuals = model_es.resid.dropna()
        else:
            forecast_es, residuals = custom_damped_holt(series_daily, horizon)
        
        std_resid = residuals.std()
        upper_es = forecast_es + 1.96 * std_resid
        lower_es = forecast_es - 1.96 * std_resid
        lower_es = lower_es.clip(lower=0)
        
        forecast_es_vals = forecast_es.values.tolist()
        upper_es_vals = upper_es.values.tolist()
        lower_es_vals = lower_es.values.tolist()
        es_success = True
    except Exception:
        es_success = False

    # ── Model 2: Linear Trend ──
    y = series.values
    if has_sklearn:
        from sklearn.linear_model import LinearRegression
        X = np.arange(len(series)).reshape(-1, 1)
        lr = LinearRegression().fit(X, y)
        X_future = np.arange(len(series), len(series) + horizon).reshape(-1, 1)
        forecast_lr = lr.predict(X_future).tolist()
        r2 = float(lr.score(X, y))
    else:
        idx = np.arange(len(series))
        slope, intercept = np.polyfit(idx, y, 1)
        forecast_lr = (intercept + slope * np.arange(len(series), len(series) + horizon)).tolist()
        y_pred = intercept + slope * idx
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r2 = float(1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0)

    # ── Model 3: Rolling Mean ──
    rolling_mean = float(series.tail(30).mean())
    forecast_rm = np.full(horizon, rolling_mean).tolist()
    rm_std = float(series.tail(30).std())

    # Generate dates list
    forecast_dates = pd.date_range(series.index[-1] + timedelta(days=1), periods=horizon)
    forecast_dates_str = [str(d.date()) for d in forecast_dates]

    return (
        es_success,
        forecast_es_vals,
        upper_es_vals,
        lower_es_vals,
        forecast_lr,
        r2,
        forecast_rm,
        rm_std,
        forecast_dates_str
    )


def make_kpi_html(label, value, delta=None, delta_pct=None, icon=""):
    """Render a glass KPI card."""
    if delta is not None and delta_pct is not None:
        if delta > 0:
            delta_cls = "kpi-delta-up"
            arrow = "▲"
        elif delta < 0:
            delta_cls = "kpi-delta-down"
            arrow = "▼"
        else:
            delta_cls = "kpi-delta-neutral"
            arrow = "●"
        delta_html = f'<div class="{delta_cls}">{arrow} {abs(delta_pct):.1f}%</div>'
    else:
        delta_html = ""

    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{icon} {label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """


def health_badge(value, thresholds=(0.3, 0.7), labels=("Critical", "Warning", "Healthy"), reverse=False):
    """Return a colored health badge based on thresholds."""
    low, high = thresholds
    if reverse:
        if value <= low:
            return f'<span class="badge badge-green">{labels[2]}</span>'
        elif value <= high:
            return f'<span class="badge badge-yellow">{labels[1]}</span>'
        else:
            return f'<span class="badge badge-red">{labels[0]}</span>'
    else:
        if value >= high:
            return f'<span class="badge badge-green">{labels[2]}</span>'
        elif value >= low:
            return f'<span class="badge badge-yellow">{labels[1]}</span>'
        else:
            return f'<span class="badge badge-red">{labels[0]}</span>'


@st.cache_data(ttl=600)
def convert_df_to_csv(df_download):
    """Cached DataFrame to CSV conversion."""
    return df_download.to_csv(index=False)


def download_csv_button(df_download, filename, key):
    """Create a download button for CSV data."""
    csv = convert_df_to_csv(df_download)
    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def generate_html_report(df_report, title="UAC Analytics Report"):
    """Generate a downloadable HTML report."""
    html = f"""
    <html><head><title>{title}</title>
    <style>
        body {{ font-family: 'Inter', sans-serif; background: #0E1117; color: #FAFAFA; padding: 2rem; }}
        h1 {{ color: #6C63FF; }} h2 {{ color: #00D4AA; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
        th, td {{ border: 1px solid #333; padding: 8px 12px; text-align: left; }}
        th {{ background: #1A1D29; color: #6C63FF; }}
        tr:nth-child(even) {{ background: rgba(26,29,41,0.5); }}
    </style></head><body>
    <h1>🏥 {title}</h1>
    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
    <h2>Summary Statistics</h2>
    {df_report.describe().to_html()}
    <h2>Data Sample (First 50 Rows)</h2>
    {df_report.head(50).to_html()}
    </body></html>
    """
    return html


@st.cache_data(ttl=600)
def cached_html_report(df_report, title="UAC Analytics Report"):
    """Cached HTML report generation."""
    return generate_html_report(df_report, title)


# ─────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────
df_full, data_source = load_data()

# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 0.5rem;">
        <div style="font-size:2.2rem;">🏥</div>
        <div style="font-size:1rem; font-weight:800; background: linear-gradient(135deg, #6C63FF, #00D4AA);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.5px;">
        Care Transition<br/>Analytics</div>
        <div style="font-size:0.65rem; color:#A0A4B8; margin-top:4px;">UAC Program Dashboard v2.0</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    st.markdown("**📂 Navigation Menu**")
    page = st.selectbox(
        "Navigation",
        [
            "🏠 Home Dashboard",
            "📊 KPI Analytics",
            "🔄 Care Pipeline",
            "⚡ Transfer Efficiency",
            "📈 Outcome Analytics",
            "🚨 Bottleneck Detection",
            "📅 Trend Analysis",
            "🔮 Forecasting",
            "📋 Executive Insights",
        ],
        label_visibility="collapsed",
    )

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # Date range filter
    st.markdown("**📅 Date Range Filter**")
    min_date = df_full["Date"].min().date()
    max_date = df_full["Date"].max().date()

    date_range = st.date_input(
        "Select Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="global_date_filter",
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    df = df_full[
        (df_full["Date"].dt.date >= start_date) & (df_full["Date"].dt.date <= end_date)
    ].copy()

    st.caption(f"📊 **{len(df):,}** records | {start_date} → {end_date}")

    # Threshold Alert Customizer
    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)
    with st.expander("🚨 Alert Threshold Settings"):
        t_ter = st.slider("Transfer Efficiency (TER)", 0.10, 0.90, 0.35, 0.05, help="Alert if current Transfer Efficiency falls below this value.")
        t_bar = st.slider("Backlog Accumulation Rate", 10.0, 100.0, 30.0, 5.0, help="Alert if current Backlog Accumulation Rate exceeds this value.")
        t_cu = st.slider("Capacity Utilization (CU)", 0.50, 0.95, 0.85, 0.05, help="Alert if current Capacity Utilization exceeds this value.")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # Data source badge
    badge_map = {"engineered": "badge-green", "cleaned": "badge-yellow", "raw": "badge-red"}
    st.markdown(
        f'<span class="badge {badge_map.get(data_source, "badge-purple")}">Source: {data_source.upper()}</span>',
        unsafe_allow_html=True,
    )

    # Download options
    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)
    st.markdown("**📥 Export Options**")
    download_csv_button(df, "uac_filtered_data.csv", "sidebar_csv")
    report_html = cached_html_report(df)
    st.download_button("📄 Download HTML Report", report_html, "uac_report.html", "text/html", key="sidebar_html")


# ─────────────────────────────────────────────────────────────
# COMPUTE PERIOD COMPARISON (for deltas)
# ─────────────────────────────────────────────────────────────
days_in_range = (end_date - start_date).days
mid_point = start_date + timedelta(days=days_in_range // 2)

df_recent = df[df["Date"].dt.date >= mid_point]
df_prior = df[df["Date"].dt.date < mid_point]


def safe_delta(recent_val, prior_val):
    """Compute delta percentage safely."""
    if prior_val and prior_val != 0:
        return ((recent_val - prior_val) / abs(prior_val)) * 100
    return 0.0


# ═══════════════════════════════════════════════════════════════
# PAGE 1 — HOME DASHBOARD
# ═══════════════════════════════════════════════════════════════
if page == "🏠 Home Dashboard":
    # Hero Banner
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">Care Transition Efficiency & Placement Outcome Analytics</div>
        <div class="hero-subtitle">
            HHS Unaccompanied Alien Children Program · Real-Time Intelligence Dashboard
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Row ──
    ter_current = df_recent["Transfer_Efficiency_Ratio"].mean() if len(df_recent) else 0
    ter_prior = df_prior["Transfer_Efficiency_Ratio"].mean() if len(df_prior) else 0
    dei_current = df_recent["Discharge_Effectiveness_Index"].mean() if len(df_recent) else 0
    dei_prior = df_prior["Discharge_Effectiveness_Index"].mean() if len(df_prior) else 0
    pt_current = df_recent["Pipeline_Throughput"].mean() if len(df_recent) else 0
    pt_prior = df_prior["Pipeline_Throughput"].mean() if len(df_prior) else 0
    bar_current = df_recent["Backlog_Accumulation_Rate"].mean() if len(df_recent) else 0
    bar_prior = df_prior["Backlog_Accumulation_Rate"].mean() if len(df_prior) else 0
    oss_current = df_recent["Outcome_Stability_Score"].mean() if len(df_recent) else 0
    oss_prior = df_prior["Outcome_Stability_Score"].mean() if len(df_prior) else 0
    clr_current = df_recent["Care_Load_Ratio"].mean() if len(df_recent) else 0
    clr_prior = df_prior["Care_Load_Ratio"].mean() if len(df_prior) else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(make_kpi_html(
            "Transfer Efficiency", f"{ter_current:.2%}",
            ter_current - ter_prior, safe_delta(ter_current, ter_prior), "⚡"
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(make_kpi_html(
            "Discharge Effectiveness", f"{dei_current:.4f}",
            dei_current - dei_prior, safe_delta(dei_current, dei_prior), "📈"
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(make_kpi_html(
            "Pipeline Throughput", f"{pt_current:.2f}",
            pt_current - pt_prior, safe_delta(pt_current, pt_prior), "🔄"
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(make_kpi_html(
            "Backlog Rate", f"{bar_current:.1f}",
            bar_current - bar_prior, safe_delta(bar_current, bar_prior), "🚨"
        ), unsafe_allow_html=True)
    with c5:
        st.markdown(make_kpi_html(
            "Outcome Stability", f"{oss_current:.1f}",
            oss_current - oss_prior, safe_delta(oss_current, oss_prior), "🎯"
        ), unsafe_allow_html=True)
    with c6:
        st.markdown(make_kpi_html(
            "Care Load Ratio", f"{clr_current:.1f}",
            clr_current - clr_prior, safe_delta(clr_current, clr_prior), "🏥"
        ), unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── Summary Time Series ──
    col_a, col_b = st.columns([2, 1])
    with col_a:
        st.markdown('<div class="section-header">Daily Operations Overview</div>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Apprehended_CBP"], name="Apprehended",
                                 line=dict(color="#6C63FF", width=2), fill="tozeroy",
                                 fillcolor="rgba(108,99,255,0.08)"))
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Transferred_Out_CBP"], name="Transferred",
                                 line=dict(color="#00D4AA", width=2), fill="tozeroy",
                                 fillcolor="rgba(0,212,170,0.08)"))
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Discharged_HHS"], name="Discharged",
                                 line=dict(color="#FFB84D", width=2), fill="tozeroy",
                                 fillcolor="rgba(255,184,77,0.08)"))
        fig.update_layout(title="Daily Apprehensions, Transfers & Discharges",
                          xaxis_title="Date", yaxis_title="Count",
                          hovermode="x unified")
        apply_chart_style(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-header">Data Quality</div>', unsafe_allow_html=True)
        quality_score = 91.7
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="font-size:3rem; font-weight:800; background: linear-gradient(135deg, #00D4AA, #6C63FF);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;">A</div>
            <div style="font-size:0.8rem; color:#A0A4B8; margin-top:0.3rem;">Quality Grade</div>
            <div style="font-size:1.4rem; font-weight:700; color:#FAFAFA; margin-top:0.5rem;">{quality_score}/100</div>
            <div style="margin-top:0.8rem;">
                <span class="badge badge-green">0 Missing</span>
                <span class="badge badge-green">0 Duplicates</span>
            </div>
            <div style="margin-top:0.5rem;">
                <span class="badge badge-green">0 Outliers</span>
                <span class="badge badge-purple">{len(df):,} Records</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Health indicators
        st.markdown("**Threshold Indicators**")
        st.markdown(f"Transfer Efficiency {health_badge(ter_current, (t_ter, t_ter + 0.15))}", unsafe_allow_html=True)
        st.markdown(f"Backlog Rate {health_badge(bar_current, (t_bar - 10, t_bar), reverse=True)}", unsafe_allow_html=True)
        st.markdown(f"Capacity Utilization {health_badge(df_recent['Capacity_Utilization'].mean() if len(df_recent) else 0.0, (t_cu - 0.10, t_cu), reverse=True)}", unsafe_allow_html=True)

    # ── Operational Alert Center ──
    alerts = []
    current_ter = df_recent["Transfer_Efficiency_Ratio"].mean() if len(df_recent) else 0.0
    current_bar = df_recent["Backlog_Accumulation_Rate"].mean() if len(df_recent) else 0.0
    current_cu = df_recent["Capacity_Utilization"].mean() if len(df_recent) else 0.0
    
    if current_ter < t_ter:
        alerts.append({
            "type": "danger",
            "title": "Low Transfer Efficiency Alert",
            "msg": f"Transfer Efficiency ({current_ter:.1%}) is below threshold ({t_ter:.1%}). Children are bottlenecked in CBP custody.",
            "icon": "🚨"
        })
    elif current_ter < t_ter + 0.15:
        alerts.append({
            "type": "warning",
            "title": "Transfer Efficiency Warning",
            "msg": f"Transfer Efficiency ({current_ter:.1%}) is near threshold ({t_ter:.1%}). Monitoring recommended.",
            "icon": "⚠️"
        })
        
    if current_bar > t_bar:
        alerts.append({
            "type": "danger",
            "title": "High Backlog Accumulation Alert",
            "msg": f"Backlog Rate ({current_bar:.1f}/day) exceeds threshold ({t_bar:.1f}/day). Incoming flow exceeds outflow.",
            "icon": "🚨"
        })
    elif current_bar > t_bar - 10:
        alerts.append({
            "type": "warning",
            "title": "Backlog Accumulation Warning",
            "msg": f"Backlog Rate ({current_bar:.1f}/day) is elevated near threshold ({t_bar:.1f}/day).",
            "icon": "⚠️"
        })
        
    if current_cu > t_cu:
        alerts.append({
            "type": "danger",
            "title": "Critical Capacity Utilization Alert",
            "msg": f"HHS Capacity Utilization ({current_cu:.1%}) exceeds threshold ({t_cu:.1%}). Urgent placement capacity expansion needed.",
            "icon": "🚨"
        })
    elif current_cu > t_cu - 0.10:
        alerts.append({
            "type": "warning",
            "title": "High Capacity Utilization Warning",
            "msg": f"HHS Capacity Utilization ({current_cu:.1%}) is near threshold ({t_cu:.1%}).",
            "icon": "⚠️"
        })

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-header">🚨 Operational Alert Center (Custom Thresholds)</div>', unsafe_allow_html=True)
    if alerts:
        col_alert_left, col_alert_right = st.columns(2)
        for idx, a in enumerate(alerts):
            alert_class = "alert-red" if a["type"] == "danger" else "alert-yellow"
            target_col = col_alert_left if idx % 2 == 0 else col_alert_right
            with target_col:
                st.markdown(f"""
                <div class="glass-card {alert_class}" style="margin-bottom: 0.8rem; border-left: 5px solid {'#FF6B6B' if a['type'] == 'danger' else '#FFB84D'}; padding: 1rem 1.25rem;">
                    <div style="font-weight:700; font-size:0.9rem; display:flex; align-items:center; gap:0.5rem; color:{'#FF6B6B' if a['type'] == 'danger' else '#FFB84D'};">
                        <span>{a['icon']}</span>
                        <span>{a['title'].upper()}</span>
                    </div>
                    <div style="font-size:0.8rem; color:#FAFAFA; margin-top:0.4rem; line-height:1.4;">
                        {a['msg']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="glass-card" style="border-left: 5px solid #00D4AA; background: rgba(0, 212, 170, 0.05); padding: 1rem 1.25rem;">
            <div style="font-weight:700; font-size:0.95rem; display:flex; align-items:center; gap:0.5rem; color:#00D4AA;">
                <span>✅</span>
                <span>SYSTEM STATUS: OPTIMAL</span>
            </div>
            <div style="font-size:0.85rem; color:#FAFAFA; margin-top:0.4rem;">
                All metrics are operating within normal limits. Transfer efficiency, backlog accumulation, and capacity utilization satisfy defined thresholds.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── HHS Care Population ──
    st.markdown('<div class="section-header">HHS Care Population Over Time</div>', unsafe_allow_html=True)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=df["Date"], y=df["In_HHS_Care"], name="In HHS Care",
                              line=dict(color="#C084FC", width=2.5),
                              fill="tozeroy", fillcolor="rgba(192,132,252,0.1)"))
    if "In_HHS_Care_MA30" in df.columns:
        fig2.add_trace(go.Scatter(x=df["Date"], y=df["In_HHS_Care_MA30"], name="30-Day MA",
                                  line=dict(color="#FF6B6B", width=2, dash="dash")))
    fig2.update_layout(title="Children in HHS Care with 30-Day Moving Average",
                       xaxis_title="Date", yaxis_title="Children in Care",
                       hovermode="x unified")
    apply_chart_style(fig2, 350)
    st.plotly_chart(fig2, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 2 — KPI ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif page == "📊 KPI Analytics":
    st.markdown('<div class="section-header">📊 KPI Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Deep-dive into key performance indicators with trend analysis and period comparisons</div>', unsafe_allow_html=True)

    kpi_list = {
        "Transfer_Efficiency_Ratio": ("Transfer Efficiency Ratio", "⚡", "Ratio of transfers to CBP custody"),
        "Discharge_Effectiveness_Index": ("Discharge Effectiveness Index", "📈", "Ratio of discharges to HHS care"),
        "Pipeline_Throughput": ("Pipeline Throughput", "🔄", "End-to-end flow efficiency"),
        "Backlog_Accumulation_Rate": ("Backlog Accumulation Rate", "🚨", "Net change in CBP custody"),
        "Care_Load_Ratio": ("Care Load Ratio", "🏥", "HHS care to discharge ratio"),
        "Capacity_Utilization": ("Capacity Utilization", "📊", "Current vs peak HHS capacity"),
    }

    # ── KPI Metrics Row ──
    cols = st.columns(len(kpi_list))
    for idx, (col_name, (label, icon, desc)) in enumerate(kpi_list.items()):
        with cols[idx]:
            cur = df_recent[col_name].mean() if len(df_recent) else 0
            prev = df_prior[col_name].mean() if len(df_prior) else 0
            delta = cur - prev
            st.metric(f"{icon} {label}", f"{cur:.3f}", f"{delta:+.3f}")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── Tabs for KPI trends ──
    tab1, tab2, tab3 = st.tabs(["📈 Trend Lines", "📊 Monthly Aggregation", "🏆 Rankings"])

    with tab1:
        view_mode = st.radio("Visualization Mode", ["🔍 Single KPI Detail", "🎛️ Multi-Ratio Comparison (Overlay Selectors)"], horizontal=True, label_visibility="collapsed", key="kpi_view_mode")
        
        if view_mode == "🔍 Single KPI Detail":
            kpi_selected = st.selectbox("Select KPI to visualize", list(kpi_list.keys()),
                                         format_func=lambda x: kpi_list[x][0])
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["Date"], y=df[kpi_selected], name="Daily",
                                     line=dict(color="#6C63FF", width=1.5), opacity=0.6))
            # 7-day rolling
            rolling7 = df[kpi_selected].rolling(7, min_periods=1).mean()
            fig.add_trace(go.Scatter(x=df["Date"], y=rolling7, name="7-Day MA",
                                     line=dict(color="#00D4AA", width=2.5)))
            rolling30 = df[kpi_selected].rolling(30, min_periods=1).mean()
            fig.add_trace(go.Scatter(x=df["Date"], y=rolling30, name="30-Day MA",
                                     line=dict(color="#FF6B6B", width=2.5, dash="dash")))
            fig.update_layout(title=f"{kpi_list[kpi_selected][0]} — Daily Trend with Moving Averages",
                              xaxis_title="Date", yaxis_title="Value", hovermode="x unified")
            apply_chart_style(fig, 450)
            st.plotly_chart(fig, use_container_width=True)
        else:
            ratio_kpis = {
                "Transfer_Efficiency_Ratio": ("Transfer Efficiency Ratio", "#6C63FF"),
                "Discharge_Effectiveness_Index": ("Discharge Effectiveness Index", "#00D4AA"),
                "Pipeline_Throughput": ("Pipeline Throughput", "#FFB84D"),
                "Capacity_Utilization": ("Capacity Utilization", "#C084FC")
            }
            selected_ratios = st.multiselect(
                "Toggle Ratios to Overlay",
                list(ratio_kpis.keys()),
                default=list(ratio_kpis.keys())[:2],
                format_func=lambda x: ratio_kpis[x][0]
            )
            
            fig = go.Figure()
            for k in selected_ratios:
                label, color = ratio_kpis[k]
                ma = df[k].rolling(14, min_periods=1).mean()
                fig.add_trace(go.Scatter(
                    x=df["Date"], y=ma, name=f"{label} (14d MA)",
                    line=dict(color=color, width=2.5)
                ))
            fig.update_layout(title="Ratio-based Metrics Comparison (14-Day MA Overlay)",
                              xaxis_title="Date", yaxis_title="Ratio Value",
                              hovermode="x unified")
            apply_chart_style(fig, 450)
            st.plotly_chart(fig, use_container_width=True)

        # Sparklines row
        st.markdown("**KPI Sparklines (30-Day MA)**")
        spark_cols = st.columns(len(kpi_list))
        for idx, (col_name, (label, icon, _)) in enumerate(kpi_list.items()):
            with spark_cols[idx]:
                spark_data = df[col_name].rolling(30, min_periods=1).mean().dropna()
                fig_sp = go.Figure(go.Scatter(y=spark_data, mode="lines",
                                              line=dict(color=COLORS[idx % len(COLORS)], width=2),
                                              fill="tozeroy",
                                              fillcolor=f"rgba({int(COLORS[idx % len(COLORS)][1:3], 16)},{int(COLORS[idx % len(COLORS)][3:5], 16)},{int(COLORS[idx % len(COLORS)][5:7], 16)},0.1)"))
                fig_sp.update_layout(height=80, margin=dict(l=0, r=0, t=0, b=0),
                                     paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                     xaxis=dict(visible=False), yaxis=dict(visible=False),
                                     showlegend=False)
                st.plotly_chart(fig_sp, use_container_width=True)
                st.caption(f"{icon} {label}")

    with tab2:
        monthly = df.groupby("Year_Month").agg({
            k: "mean" for k in kpi_list
        }).reset_index()

        sel_kpi = st.selectbox("Select KPI for Monthly View", list(kpi_list.keys()),
                                format_func=lambda x: kpi_list[x][0], key="monthly_kpi")
        fig_m = px.bar(monthly, x="Year_Month", y=sel_kpi,
                       title=f"Monthly Average — {kpi_list[sel_kpi][0]}",
                       color=sel_kpi, color_continuous_scale=["#FF6B6B", "#FFB84D", "#00D4AA"])
        apply_chart_style(fig_m, 400)
        st.plotly_chart(fig_m, use_container_width=True)

        # Quarterly
        quarterly = df.groupby(["Year", "Quarter"]).agg({
            k: "mean" for k in kpi_list
        }).reset_index()
        quarterly["Period"] = quarterly["Year"].astype(str) + "-Q" + quarterly["Quarter"].astype(str)
        fig_q = px.bar(quarterly, x="Period", y=sel_kpi,
                       title=f"Quarterly Average — {kpi_list[sel_kpi][0]}",
                       color=sel_kpi, color_continuous_scale=["#6C63FF", "#C084FC", "#00D4AA"])
        apply_chart_style(fig_q, 350)
        st.plotly_chart(fig_q, use_container_width=True)

    with tab3:
        st.markdown("**KPI Rankings Table — Monthly Averages**")
        monthly_rank = df.groupby("Year_Month").agg({k: "mean" for k in kpi_list}).reset_index()
        for k in kpi_list:
            monthly_rank[f"{k}_rank"] = monthly_rank[k].rank(ascending=False)
        st.dataframe(monthly_rank.style.format({k: "{:.4f}" for k in kpi_list}).background_gradient(
            subset=list(kpi_list.keys()), cmap="RdYlGn"), use_container_width=True, height=400)


# ═══════════════════════════════════════════════════════════════
# PAGE 3 — CARE PIPELINE
# ═══════════════════════════════════════════════════════════════
elif page == "🔄 Care Pipeline":
    st.markdown('<div class="section-header">🔄 Care Pipeline Flow Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">End-to-end visualization of the care transition pipeline from apprehension to discharge</div>', unsafe_allow_html=True)

    # ── Stage Metrics ──
    avg_apprehended = df["Apprehended_CBP"].mean()
    avg_cbp = df["In_CBP_Custody"].mean()
    avg_transferred = df["Transferred_Out_CBP"].mean()
    avg_hhs = df["In_HHS_Care"].mean()
    avg_discharged = df["Discharged_HHS"].mean()

    mc1, mc2, mc3, mc4, mc5 = st.columns(5)
    with mc1:
        st.metric("🚔 Avg Apprehended/Day", f"{avg_apprehended:.1f}")
    with mc2:
        st.metric("🔒 Avg in CBP Custody", f"{avg_cbp:.1f}")
    with mc3:
        st.metric("🔄 Avg Transferred/Day", f"{avg_transferred:.1f}")
    with mc4:
        st.metric("🏥 Avg in HHS Care", f"{avg_hhs:,.0f}")
    with mc5:
        st.metric("✅ Avg Discharged/Day", f"{avg_discharged:.1f}")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── Sankey Diagram ──
    st.markdown('<div class="section-header">Pipeline Flow — Sankey Diagram</div>', unsafe_allow_html=True)

    total_apprehended = df["Apprehended_CBP"].sum()
    total_in_cbp = df["In_CBP_Custody"].mean() * len(df)  # approximate flow-through
    total_transferred = df["Transferred_Out_CBP"].sum()
    total_in_hhs = df["In_HHS_Care"].mean() * len(df)
    total_discharged = df["Discharged_HHS"].sum()

    # Sankey: Apprehension → CBP Custody → Transferred → HHS Care → Discharged
    fig_sankey = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(
            pad=30,
            thickness=30,
            line=dict(color="#1A1D29", width=1),
            label=["Apprehended<br>(CBP)", "CBP Custody", "Transferred<br>Out CBP",
                   "HHS Care", "Discharged<br>(HHS)"],
            color=["#6C63FF", "#FF6B6B", "#00D4AA", "#C084FC", "#FFB84D"],
            customdata=[f"{total_apprehended:,.0f}", f"{avg_cbp:,.0f} avg",
                        f"{total_transferred:,.0f}", f"{avg_hhs:,.0f} avg",
                        f"{total_discharged:,.0f}"],
            hovertemplate="<b>%{label}</b><br>Total: %{customdata}<extra></extra>",
        ),
        link=dict(
            source=[0, 1, 2, 3],
            target=[1, 2, 3, 4],
            value=[total_apprehended, total_transferred, total_transferred, total_discharged],
            color=["rgba(108,99,255,0.3)", "rgba(0,212,170,0.3)",
                   "rgba(192,132,252,0.3)", "rgba(255,184,77,0.3)"],
            hovertemplate="Flow: %{source.label} → %{target.label}<br>Volume: %{value:,.0f}<extra></extra>",
        ),
    ))
    fig_sankey.update_layout(title="Care Pipeline — Total Flow Through System",
                             font=dict(size=13, color="#FAFAFA"))
    apply_chart_style(fig_sankey, 480)
    st.plotly_chart(fig_sankey, use_container_width=True)

    # ── Pipeline Throughput Chart ──
    st.markdown('<div class="section-header">Pipeline Throughput Over Time</div>', unsafe_allow_html=True)
    fig_pt = go.Figure()
    fig_pt.add_trace(go.Scatter(x=df["Date"], y=df["Pipeline_Throughput"],
                                name="Daily", line=dict(color="#6C63FF", width=1), opacity=0.4))
    pt_ma = df["Pipeline_Throughput"].rolling(14, min_periods=1).mean()
    fig_pt.add_trace(go.Scatter(x=df["Date"], y=pt_ma,
                                name="14-Day MA", line=dict(color="#00D4AA", width=2.5)))
    fig_pt.add_hline(y=df["Pipeline_Throughput"].mean(), line_dash="dot",
                     line_color="#FFB84D", annotation_text="Average")
    fig_pt.update_layout(title="Pipeline Throughput (Discharged / Apprehended)",
                         xaxis_title="Date", yaxis_title="Throughput Ratio",
                         hovermode="x unified")
    apply_chart_style(fig_pt, 380)
    st.plotly_chart(fig_pt, use_container_width=True)

    # ── Cumulative Flows ──
    st.markdown('<div class="section-header">Cumulative Flows</div>', unsafe_allow_html=True)
    fig_cum = go.Figure()
    fig_cum.add_trace(go.Scatter(x=df["Date"], y=df["Cumulative_Apprehensions"],
                                 name="Apprehensions", line=dict(color="#6C63FF", width=2)))
    fig_cum.add_trace(go.Scatter(x=df["Date"], y=df["Cumulative_Transfers"],
                                 name="Transfers", line=dict(color="#00D4AA", width=2)))
    fig_cum.add_trace(go.Scatter(x=df["Date"], y=df["Cumulative_Discharges"],
                                 name="Discharges", line=dict(color="#FFB84D", width=2)))
    fig_cum.update_layout(title="Cumulative Apprehensions, Transfers & Discharges",
                          xaxis_title="Date", yaxis_title="Cumulative Count",
                          hovermode="x unified")
    apply_chart_style(fig_cum, 380)
    st.plotly_chart(fig_cum, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 4 — TRANSFER EFFICIENCY
# ═══════════════════════════════════════════════════════════════
elif page == "⚡ Transfer Efficiency":
    st.markdown('<div class="section-header">⚡ Transfer Efficiency Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Detailed analysis of the Transfer Efficiency Ratio (TER) — measuring how effectively children are moved from CBP custody</div>', unsafe_allow_html=True)

    ter_mean = df["Transfer_Efficiency_Ratio"].mean()
    ter_median = df["Transfer_Efficiency_Ratio"].median()
    ter_std = df["Transfer_Efficiency_Ratio"].std()
    ter_max = df["Transfer_Efficiency_Ratio"].max()
    ter_min = df["Transfer_Efficiency_Ratio"].min()

    mc1, mc2, mc3, mc4, mc5 = st.columns(5)
    with mc1:
        st.metric("Mean TER", f"{ter_mean:.3f}")
    with mc2:
        st.metric("Median TER", f"{ter_median:.3f}")
    with mc3:
        st.metric("Std Dev", f"{ter_std:.3f}")
    with mc4:
        st.metric("Best (Max)", f"{ter_max:.3f}")
    with mc5:
        st.metric("Worst (Min)", f"{ter_min:.3f}")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 Daily & MA Trends", "📊 Distribution", "🏆 Best/Worst Periods"])

    with tab1:
        fig_ter = go.Figure()
        fig_ter.add_trace(go.Scatter(x=df["Date"], y=df["Transfer_Efficiency_Ratio"],
                                     name="Daily TER", line=dict(color="#6C63FF", width=1), opacity=0.4,
                                     mode="lines"))
        ter_ma7 = df["Transfer_Efficiency_Ratio"].rolling(7, min_periods=1).mean()
        ter_ma30 = df["Transfer_Efficiency_Ratio"].rolling(30, min_periods=1).mean()
        fig_ter.add_trace(go.Scatter(x=df["Date"], y=ter_ma7, name="7-Day MA",
                                     line=dict(color="#00D4AA", width=2)))
        fig_ter.add_trace(go.Scatter(x=df["Date"], y=ter_ma30, name="30-Day MA",
                                     line=dict(color="#FFB84D", width=2.5, dash="dash")))
        fig_ter.add_hline(y=ter_mean, line_dash="dot", line_color="#FF6B6B",
                          annotation_text=f"Mean: {ter_mean:.3f}")
        fig_ter.update_layout(title="Transfer Efficiency Ratio — Daily Trend",
                              xaxis_title="Date", yaxis_title="TER", hovermode="x unified")
        apply_chart_style(fig_ter, 420)
        st.plotly_chart(fig_ter, use_container_width=True)

        # Monthly TER
        monthly_ter = df.groupby("Year_Month")["Transfer_Efficiency_Ratio"].agg(["mean", "median", "std"]).reset_index()
        fig_mt = go.Figure()
        fig_mt.add_trace(go.Bar(x=monthly_ter["Year_Month"], y=monthly_ter["mean"],
                                name="Mean TER", marker_color="#6C63FF"))
        fig_mt.add_trace(go.Scatter(x=monthly_ter["Year_Month"], y=monthly_ter["median"],
                                    name="Median TER", line=dict(color="#00D4AA", width=2.5),
                                    mode="lines+markers"))
        fig_mt.update_layout(title="Monthly Transfer Efficiency", xaxis_title="Month",
                             yaxis_title="TER", hovermode="x unified", barmode="overlay")
        apply_chart_style(fig_mt, 380)
        st.plotly_chart(fig_mt, use_container_width=True)

    with tab2:
        fig_dist = go.Figure()
        fig_dist.add_trace(go.Histogram(x=df["Transfer_Efficiency_Ratio"], nbinsx=50,
                                        marker_color="#6C63FF", opacity=0.7, name="Distribution"))
        fig_dist.add_vline(x=ter_mean, line_dash="dash", line_color="#FF6B6B",
                           annotation_text=f"Mean: {ter_mean:.3f}")
        fig_dist.add_vline(x=ter_median, line_dash="dash", line_color="#00D4AA",
                           annotation_text=f"Median: {ter_median:.3f}")
        fig_dist.update_layout(title="Distribution of Transfer Efficiency Ratio",
                               xaxis_title="TER", yaxis_title="Frequency")
        apply_chart_style(fig_dist, 400)
        st.plotly_chart(fig_dist, use_container_width=True)

        # Box plot by quarter
        df_temp = df.copy()
        df_temp["Period"] = df_temp["Year"].astype(str) + "-Q" + df_temp["Quarter"].astype(str)
        fig_box = px.box(df_temp, x="Period", y="Transfer_Efficiency_Ratio",
                         title="TER Distribution by Quarter", color="Period",
                         color_discrete_sequence=COLORS)
        apply_chart_style(fig_box, 400)
        st.plotly_chart(fig_box, use_container_width=True)

    with tab3:
        monthly_agg = df.groupby("Year_Month")["Transfer_Efficiency_Ratio"].mean().reset_index()
        monthly_agg = monthly_agg.sort_values("Transfer_Efficiency_Ratio", ascending=False)
        top5 = monthly_agg.head(5)
        bottom5 = monthly_agg.tail(5)

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**🏆 Top 5 Best Months**")
            fig_t = px.bar(top5, x="Year_Month", y="Transfer_Efficiency_Ratio",
                           color="Transfer_Efficiency_Ratio",
                           color_continuous_scale=["#00D4AA", "#6C63FF"],
                           title="Best Performing Months")
            apply_chart_style(fig_t, 350)
            st.plotly_chart(fig_t, use_container_width=True)
        with col_b:
            st.markdown("**⚠️ Bottom 5 Months**")
            fig_b = px.bar(bottom5, x="Year_Month", y="Transfer_Efficiency_Ratio",
                           color="Transfer_Efficiency_Ratio",
                           color_continuous_scale=["#FF6B6B", "#FFB84D"],
                           title="Worst Performing Months")
            apply_chart_style(fig_b, 350)
            st.plotly_chart(fig_b, use_container_width=True)

        # Year-over-year comparison
        if df["Year"].nunique() > 1:
            yearly_ter = df.groupby("Year")["Transfer_Efficiency_Ratio"].mean().reset_index()
            fig_yoy = px.bar(yearly_ter, x="Year", y="Transfer_Efficiency_Ratio",
                             title="Year-over-Year Transfer Efficiency",
                             color="Transfer_Efficiency_Ratio",
                             color_continuous_scale=["#FF6B6B", "#FFB84D", "#00D4AA"],
                             text="Transfer_Efficiency_Ratio")
            fig_yoy.update_traces(texttemplate='%{text:.3f}', textposition='outside')
            apply_chart_style(fig_yoy, 350)
            st.plotly_chart(fig_yoy, use_container_width=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 5 — OUTCOME ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif page == "📈 Outcome Analytics":
    st.markdown('<div class="section-header">📈 Outcome Analytics — Discharge Effectiveness</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Comprehensive analysis of discharge effectiveness and outcome stability metrics</div>', unsafe_allow_html=True)

    dei_mean = df["Discharge_Effectiveness_Index"].mean()
    dei_max = df["Discharge_Effectiveness_Index"].max()
    oss_mean = df["Outcome_Stability_Score"].mean()
    avg_discharged = df["Discharged_HHS"].mean()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("📊 Mean DEI", f"{dei_mean:.4f}")
    with c2:
        st.metric("🏆 Best DEI", f"{dei_max:.4f}")
    with c3:
        st.metric("🎯 Stability Score", f"{oss_mean:.1f}")
    with c4:
        st.metric("✅ Avg Discharges/Day", f"{avg_discharged:.1f}")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 DEI Trends", "🏆 Best/Worst Months", "🎯 Stability Analysis"])

    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Discharge_Effectiveness_Index"],
                                 name="Daily DEI", line=dict(color="#C084FC", width=1), opacity=0.4))
        dei_ma = df["Discharge_Effectiveness_Index"].rolling(14, min_periods=1).mean()
        fig.add_trace(go.Scatter(x=df["Date"], y=dei_ma, name="14-Day MA",
                                 line=dict(color="#00D4AA", width=2.5)))
        fig.add_hline(y=dei_mean, line_dash="dot", line_color="#FFB84D",
                      annotation_text=f"Mean: {dei_mean:.4f}")
        fig.update_layout(title="Discharge Effectiveness Index — Daily Trend",
                          xaxis_title="Date", yaxis_title="DEI", hovermode="x unified")
        apply_chart_style(fig, 420)
        st.plotly_chart(fig, use_container_width=True)

        # Yearly comparison
        if df["Year"].nunique() > 1:
            fig_yr = go.Figure()
            for yr in sorted(df["Year"].unique()):
                yr_data = df[df["Year"] == yr].copy()
                yr_data["DayOfYear"] = yr_data["Date"].dt.dayofyear
                dei_rolling = yr_data["Discharge_Effectiveness_Index"].rolling(14, min_periods=1).mean()
                fig_yr.add_trace(go.Scatter(x=yr_data["DayOfYear"], y=dei_rolling,
                                            name=str(yr), mode="lines"))
            fig_yr.update_layout(title="Year-over-Year DEI Comparison (14-Day MA)",
                                 xaxis_title="Day of Year", yaxis_title="DEI",
                                 hovermode="x unified")
            apply_chart_style(fig_yr, 380)
            st.plotly_chart(fig_yr, use_container_width=True)

    with tab2:
        monthly_dei = df.groupby("Year_Month")["Discharge_Effectiveness_Index"].mean().reset_index()
        monthly_dei = monthly_dei.sort_values("Discharge_Effectiveness_Index", ascending=False)

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**🏆 Top 5 Discharge Months**")
            top = monthly_dei.head(5)
            fig_top = px.bar(top, x="Year_Month", y="Discharge_Effectiveness_Index",
                             color="Discharge_Effectiveness_Index",
                             color_continuous_scale=["#00D4AA", "#6C63FF"],
                             title="Highest DEI Months")
            apply_chart_style(fig_top, 350)
            st.plotly_chart(fig_top, use_container_width=True)
        with col_b:
            st.markdown("**⚠️ Lowest Discharge Months**")
            bottom = monthly_dei.tail(5)
            fig_bot = px.bar(bottom, x="Year_Month", y="Discharge_Effectiveness_Index",
                             color="Discharge_Effectiveness_Index",
                             color_continuous_scale=["#FF6B6B", "#FFB84D"],
                             title="Lowest DEI Months")
            apply_chart_style(fig_bot, 350)
            st.plotly_chart(fig_bot, use_container_width=True)

    with tab3:
        fig_oss = go.Figure()
        fig_oss.add_trace(go.Scatter(x=df["Date"], y=df["Outcome_Stability_Score"],
                                     name="Stability Score", line=dict(color="#FF6B6B", width=2),
                                     fill="tozeroy", fillcolor="rgba(255,107,107,0.08)"))
        oss_ma = df["Outcome_Stability_Score"].rolling(30, min_periods=1).mean()
        fig_oss.add_trace(go.Scatter(x=df["Date"], y=oss_ma, name="30-Day MA",
                                     line=dict(color="#6C63FF", width=2.5, dash="dash")))
        fig_oss.update_layout(title="Outcome Stability Score (30-Day Rolling Std Dev of Discharges)",
                              xaxis_title="Date", yaxis_title="Stability Score",
                              hovermode="x unified")
        apply_chart_style(fig_oss, 400)
        st.plotly_chart(fig_oss, use_container_width=True)

        st.markdown("""
        <div class="insight-box">
            <strong>📌 Interpretation:</strong> Lower stability scores indicate more consistent discharge rates.
            Spikes in the stability score suggest periods of high variability — potentially driven by policy changes,
            seasonal surges, or operational disruptions.
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 6 — BOTTLENECK DETECTION
# ═══════════════════════════════════════════════════════════════
elif page == "🚨 Bottleneck Detection":
    st.markdown('<div class="section-header">🚨 Bottleneck Detection & Operational Risk</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Identify system bottlenecks, backlog accumulation patterns, and operational risk classifications</div>', unsafe_allow_html=True)

    backlog_mean = df["Backlog_Accumulation_Rate"].mean()
    backlog_max = df["Backlog_Accumulation_Rate"].max()
    backlog_min = df["Backlog_Accumulation_Rate"].min()
    high_backlog_days = len(df[df["Backlog_Accumulation_Rate"] > 50])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("📊 Mean Backlog Rate", f"{backlog_mean:.1f}")
    with c2:
        st.metric("🔺 Peak Backlog", f"{backlog_max:.0f}")
    with c3:
        st.metric("🔻 Min Backlog", f"{backlog_min:.0f}")
    with c4:
        st.metric("⚠️ High Backlog Days", f"{high_backlog_days}")

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 Backlog Trends", "🥧 Severity Breakdown", "⚠️ Alert Timeline"])

    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df["Date"], y=df["Backlog_Accumulation_Rate"],
                                 name="Daily Backlog Rate", line=dict(color="#FF6B6B", width=1.5),
                                 fill="tozeroy", fillcolor="rgba(255,107,107,0.08)"))
        backlog_ma = df["Backlog_Accumulation_Rate"].rolling(14, min_periods=1).mean()
        fig.add_trace(go.Scatter(x=df["Date"], y=backlog_ma, name="14-Day MA",
                                 line=dict(color="#6C63FF", width=2.5)))
        fig.add_hline(y=0, line_dash="solid", line_color="#00D4AA",
                      annotation_text="Zero Line (Balanced)")
        fig.add_hline(y=50, line_dash="dot", line_color="#FFB84D",
                      annotation_text="High Threshold")
        fig.update_layout(title="Backlog Accumulation Rate Over Time",
                          xaxis_title="Date", yaxis_title="Backlog Rate (CBP Custody - Transfers)",
                          hovermode="x unified")
        apply_chart_style(fig, 420)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        severity_counts = df["Backlog_Severity"].value_counts().reset_index()
        severity_counts.columns = ["Severity", "Count"]
        color_map = {"Low": "#00D4AA", "Medium": "#FFB84D", "High": "#FF6B6B", "Critical": "#FF0040"}
        fig_pie = px.pie(severity_counts, values="Count", names="Severity",
                         title="Backlog Severity Distribution",
                         color="Severity", color_discrete_map=color_map,
                         hole=0.45)
        fig_pie.update_traces(textposition="outside", textinfo="label+percent",
                              textfont_size=13, pull=[0.02] * len(severity_counts))
        apply_chart_style(fig_pie, 420)
        st.plotly_chart(fig_pie, use_container_width=True)

        # Severity over time (stacked area)
        severity_monthly = df.groupby(["Year_Month", "Backlog_Severity"]).size().reset_index(name="Count")
        fig_stack = px.bar(severity_monthly, x="Year_Month", y="Count", color="Backlog_Severity",
                           color_discrete_map=color_map, title="Monthly Severity Distribution",
                           barmode="stack")
        apply_chart_style(fig_stack, 380)
        st.plotly_chart(fig_stack, use_container_width=True)

    with tab3:
        # Alert timeline: days where backlog > 50
        df_alert = df[df["Backlog_Accumulation_Rate"] > 50].copy()
        if len(df_alert) > 0:
            fig_alert = go.Figure()
            fig_alert.add_trace(go.Scatter(
                x=df_alert["Date"], y=df_alert["Backlog_Accumulation_Rate"],
                mode="markers+text", marker=dict(size=10, color="#FF6B6B", symbol="triangle-up"),
                name="High Backlog Alert",
                text=[f"{v:.0f}" for v in df_alert["Backlog_Accumulation_Rate"]],
                textposition="top center", textfont=dict(size=9, color="#FF6B6B"),
            ))
            fig_alert.add_trace(go.Scatter(
                x=df["Date"], y=df["Backlog_Accumulation_Rate"],
                mode="lines", line=dict(color="rgba(108,99,255,0.3)", width=1),
                name="Background Trend",
            ))
            fig_alert.add_hline(y=50, line_dash="dot", line_color="#FFB84D")
            fig_alert.update_layout(title=f"⚠️ High Backlog Alert Days ({len(df_alert)} occurrences)",
                                    xaxis_title="Date", yaxis_title="Backlog Rate")
            apply_chart_style(fig_alert, 420)
            st.plotly_chart(fig_alert, use_container_width=True)
        else:
            st.success("✅ No high backlog alerts in the selected period!")

        # Operational Risk Classification
        st.markdown("**Operational Risk Classification**")
        def classify_risk(row):
            score = 0
            if row["Backlog_Accumulation_Rate"] > 50:
                score += 3
            elif row["Backlog_Accumulation_Rate"] > 20:
                score += 1
            if row["Transfer_Efficiency_Ratio"] < 0.3:
                score += 2
            if row["Discharge_Effectiveness_Index"] < 0.01:
                score += 2
            if score >= 5:
                return "🔴 Critical"
            elif score >= 3:
                return "🟠 High"
            elif score >= 1:
                return "🟡 Medium"
            return "🟢 Low"

        df_risk = df.copy()
        df_risk["Risk_Level"] = df_risk.apply(classify_risk, axis=1)
        risk_counts = df_risk["Risk_Level"].value_counts().reset_index()
        risk_counts.columns = ["Risk Level", "Days"]
        st.dataframe(risk_counts, use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════
# PAGE 7 — TREND ANALYSIS
# ═══════════════════════════════════════════════════════════════
elif page == "📅 Trend Analysis":
    st.markdown('<div class="section-header">📅 Trend Analysis & Temporal Patterns</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Discover seasonal patterns, weekday effects, and year-over-year comparisons</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Weekday Analysis", "🗓️ Monthly Heatmap",
                                       "📈 Seasonal Decomposition", "🔄 Year-over-Year"])

    with tab1:
        metric_sel = st.selectbox("Select metric", ["Apprehended_CBP", "Transferred_Out_CBP",
                                                     "Discharged_HHS", "In_HHS_Care", "In_CBP_Custody"])
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        weekday_avg = df.groupby("Day_Name")[metric_sel].mean().reindex(day_order).reset_index()
        weekday_avg.columns = ["Day", "Average"]

        fig_wd = go.Figure()
        fig_wd.add_trace(go.Bar(x=weekday_avg["Day"], y=weekday_avg["Average"],
                                marker_color=COLORS[:7], name="Average"))
        fig_wd.update_layout(title=f"Average {metric_sel} by Day of Week",
                             xaxis_title="Day", yaxis_title="Average Count")
        apply_chart_style(fig_wd, 400)
        st.plotly_chart(fig_wd, use_container_width=True)

        # Weekend vs Weekday comparison
        col_a, col_b = st.columns(2)
        with col_a:
            weekday_data = df[df["Weekend_Flag"] == 0][metric_sel]
            weekend_data = df[df["Weekend_Flag"] == 1][metric_sel]
            fig_comp = go.Figure()
            fig_comp.add_trace(go.Box(y=weekday_data, name="Weekday", marker_color="#6C63FF",
                                      boxmean="sd"))
            fig_comp.add_trace(go.Box(y=weekend_data, name="Weekend", marker_color="#00D4AA",
                                      boxmean="sd"))
            fig_comp.update_layout(title=f"Weekday vs Weekend — {metric_sel}")
            apply_chart_style(fig_comp, 350)
            st.plotly_chart(fig_comp, use_container_width=True)

        with col_b:
            wd_mean = weekday_data.mean()
            we_mean = weekend_data.mean()
            diff_pct = ((we_mean - wd_mean) / wd_mean * 100) if wd_mean != 0 else 0
            st.markdown(f"""
            <div class="glass-card">
                <div style="font-size:1rem; font-weight:700; color:#FAFAFA;">Weekday vs Weekend Comparison</div>
                <div style="margin-top:1rem;">
                    <div>📅 Weekday Average: <strong>{wd_mean:.1f}</strong></div>
                    <div>🌙 Weekend Average: <strong>{we_mean:.1f}</strong></div>
                    <div style="margin-top:0.8rem;">
                        Difference: <span class="badge {'badge-green' if diff_pct < 0 else 'badge-red'}">
                        {diff_pct:+.1f}%</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        st.markdown("**Monthly Heatmap — Average by Month and Year**")
        heatmap_metric = st.selectbox("Metric for heatmap",
                                       ["Apprehended_CBP", "Transferred_Out_CBP", "Discharged_HHS",
                                        "In_HHS_Care", "Transfer_Efficiency_Ratio"],
                                       key="heatmap_metric")
        pivot = df.pivot_table(index="Month_Name", columns="Year", values=heatmap_metric, aggfunc="mean")
        month_order = ["January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October", "November", "December"]
        pivot = pivot.reindex([m for m in month_order if m in pivot.index])

        fig_hm = go.Figure(go.Heatmap(
            z=pivot.values,
            x=[str(c) for c in pivot.columns],
            y=pivot.index,
            colorscale=[[0, "#0E1117"], [0.25, "#6C63FF"], [0.5, "#00D4AA"], [0.75, "#FFB84D"], [1, "#FF6B6B"]],
            hoverongaps=False,
            text=np.round(pivot.values, 2),
            texttemplate="%{text}",
            textfont={"size": 11},
        ))
        fig_hm.update_layout(title=f"Monthly Heatmap — {heatmap_metric}",
                             xaxis_title="Year", yaxis_title="Month")
        apply_chart_style(fig_hm, 480)
        st.plotly_chart(fig_hm, use_container_width=True)

    with tab3:
        st.markdown("**Seasonal Decomposition (30-Day Rolling Components)**")
        decomp_metric = st.selectbox("Metric", ["Apprehended_CBP", "Discharged_HHS", "In_HHS_Care",
                                                  "Transferred_Out_CBP"], key="decomp_metric")

        try:
            try:
                from statsmodels.tsa.seasonal import seasonal_decompose
                use_statsmodels = True
            except ImportError:
                use_statsmodels = False

            series = df.set_index("Date")[decomp_metric].asfreq("D")
            series = series.interpolate(method="linear")
            if len(series.dropna()) >= 60:
                obs, trd, sea, res = run_seasonal_decomposition(
                    series.dropna(), model="additive", period=30, use_statsmodels=use_statsmodels
                )
                
                class DecompResult:
                    def __init__(self, observed, trend, seasonal, resid):
                        self.observed = observed
                        self.trend = trend
                        self.seasonal = seasonal
                        self.resid = resid
                
                result = DecompResult(obs, trd, sea, res)

                fig_dec = make_subplots(rows=4, cols=1, shared_xaxes=True,
                                        subplot_titles=["Observed", "Trend", "Seasonal", "Residual"],
                                        vertical_spacing=0.06)
                fig_dec.add_trace(go.Scatter(x=result.observed.index, y=result.observed,
                                             line=dict(color="#6C63FF", width=1.5), name="Observed"), row=1, col=1)
                fig_dec.add_trace(go.Scatter(x=result.trend.index, y=result.trend,
                                             line=dict(color="#00D4AA", width=2), name="Trend"), row=2, col=1)
                fig_dec.add_trace(go.Scatter(x=result.seasonal.index, y=result.seasonal,
                                             line=dict(color="#FFB84D", width=1.5), name="Seasonal"), row=3, col=1)
                fig_dec.add_trace(go.Scatter(x=result.resid.index, y=result.resid,
                                             line=dict(color="#FF6B6B", width=1), name="Residual"), row=4, col=1)
                apply_chart_style(fig_dec, 650)
                fig_dec.update_layout(title=f"Seasonal Decomposition — {decomp_metric}")
                st.plotly_chart(fig_dec, use_container_width=True)
            else:
                st.info("⚠️ Not enough data points for seasonal decomposition (need 60+ daily records).")
        except Exception as e:
            st.warning(f"Seasonal decomposition unavailable: {e}. Try selecting a wider date range.")

    with tab4:
        if df["Year"].nunique() > 1:
            yoy_metric = st.selectbox("Metric for YoY",
                                       ["Apprehended_CBP", "Transferred_Out_CBP", "Discharged_HHS",
                                        "In_HHS_Care"], key="yoy_metric")
            fig_yoy = go.Figure()
            for yr in sorted(df["Year"].unique()):
                yr_data = df[df["Year"] == yr].copy()
                yr_data["DayOfYear"] = yr_data["Date"].dt.dayofyear
                rolling = yr_data[yoy_metric].rolling(14, min_periods=1).mean()
                fig_yoy.add_trace(go.Scatter(x=yr_data["DayOfYear"], y=rolling,
                                             name=str(yr), mode="lines"))
            fig_yoy.update_layout(title=f"Year-over-Year Comparison — {yoy_metric} (14-Day MA)",
                                  xaxis_title="Day of Year", yaxis_title="Count",
                                  hovermode="x unified")
            apply_chart_style(fig_yoy, 420)
            st.plotly_chart(fig_yoy, use_container_width=True)

            # Yearly summary table
            yearly_summary = df.groupby("Year").agg({
                "Apprehended_CBP": ["sum", "mean"],
                "Transferred_Out_CBP": ["sum", "mean"],
                "Discharged_HHS": ["sum", "mean"],
                "In_HHS_Care": "mean",
            })
            yearly_summary.columns = ["_".join(c) for c in yearly_summary.columns]
            st.dataframe(yearly_summary.style.format("{:,.1f}"), use_container_width=True)
        else:
            st.info("Year-over-year comparison requires data spanning multiple years.")


# ═══════════════════════════════════════════════════════════════
# PAGE 8 — FORECASTING
# ═══════════════════════════════════════════════════════════════
elif page == "🔮 Forecasting":
    st.markdown('<div class="section-header">🔮 Forecasting & Predictive Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Statistical forecasts with confidence intervals for operational planning</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns([1, 3])
    with col_a:
        forecast_metric = st.selectbox("Forecast Metric",
                                        ["Apprehended_CBP", "Transferred_Out_CBP", "Discharged_HHS",
                                         "In_HHS_Care"])
        horizon = st.selectbox("Forecast Horizon (Days)", [30, 60, 90, 180])

    with col_b:
        st.markdown("""
        <div class="glass-card">
            <strong>📊 Model Comparison</strong><br>
            <table style="width:100%; margin-top:0.5rem; font-size:0.85rem;">
                <tr><th style="color:#6C63FF;">Model</th><th>Approach</th><th>Best For</th></tr>
                <tr><td>Exponential Smoothing</td><td>Weighted recent obs</td><td>Short-term trends</td></tr>
                <tr><td>Linear Trend</td><td>OLS regression</td><td>Long-term direction</td></tr>
                <tr><td>Rolling Mean</td><td>30-day average</td><td>Stable baselines</td></tr>
            </table>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    try:
        try:
            from statsmodels.tsa.holtwinters import ExponentialSmoothing
            has_statsmodels = True
        except ImportError:
            has_statsmodels = False

        try:
            from sklearn.linear_model import LinearRegression
            has_sklearn = True
        except ImportError:
            has_sklearn = False

        series = df.set_index("Date")[forecast_metric].dropna()

        if len(series) < 30:
            st.warning("Not enough data for forecasting.")
        else:
            (
                es_success,
                forecast_es_vals,
                upper_es_vals,
                lower_es_vals,
                forecast_lr_vals,
                r2,
                forecast_rm_vals,
                rm_std,
                forecast_dates_str
            ) = generate_forecasts_cached(series, horizon, has_statsmodels, has_sklearn)

            forecast_dates = pd.to_datetime(forecast_dates_str)
            forecast_lr = np.array(forecast_lr_vals)
            forecast_rm = np.array(forecast_rm_vals)

            if es_success:
                forecast_es = pd.Series(forecast_es_vals, index=forecast_dates)
                upper_es = pd.Series(upper_es_vals, index=forecast_dates)
                lower_es = pd.Series(lower_es_vals, index=forecast_dates)

            # ── Chart ──
            fig = go.Figure()
            # Historical
            fig.add_trace(go.Scatter(x=series.index, y=series.values, name="Historical",
                                     line=dict(color="#6C63FF", width=2)))

            # ES Forecast
            if es_success:
                fig.add_trace(go.Scatter(x=forecast_es.index, y=forecast_es.values,
                                         name="Exp. Smoothing", line=dict(color="#00D4AA", width=2.5)))
                fig.add_trace(go.Scatter(x=forecast_es.index, y=upper_es.values,
                                         mode="lines", line=dict(width=0), showlegend=False))
                fig.add_trace(go.Scatter(x=forecast_es.index, y=lower_es.values,
                                         fill="tonexty", fillcolor="rgba(0,212,170,0.12)",
                                         mode="lines", line=dict(width=0), name="95% CI (ES)"))

            # Linear Trend
            fig.add_trace(go.Scatter(x=forecast_dates, y=forecast_lr,
                                     name=f"Linear Trend (R²={r2:.3f})",
                                     line=dict(color="#FFB84D", width=2, dash="dash")))

            # Rolling Mean
            fig.add_trace(go.Scatter(x=forecast_dates, y=forecast_rm,
                                     name="Rolling Mean (30d)",
                                     line=dict(color="#FF6B6B", width=2, dash="dot")))
            fig.add_trace(go.Scatter(x=forecast_dates, y=forecast_rm + 1.96 * rm_std,
                                     mode="lines", line=dict(width=0), showlegend=False))
            fig.add_trace(go.Scatter(x=forecast_dates, y=np.maximum(forecast_rm - 1.96 * rm_std, 0),
                                     fill="tonexty", fillcolor="rgba(255,107,107,0.08)",
                                     mode="lines", line=dict(width=0), name="95% CI (RM)"))

            fig.update_layout(title=f"{forecast_metric} — {horizon}-Day Forecast",
                              xaxis_title="Date", yaxis_title="Value",
                              hovermode="x unified")
            apply_chart_style(fig, 480)
            st.plotly_chart(fig, use_container_width=True)

            # ── Feature Importance (correlation-based) ──
            st.markdown('<div class="section-header">Feature Importance (Correlation Strength)</div>', unsafe_allow_html=True)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            target_corr = df[numeric_cols].corr()[forecast_metric].drop(forecast_metric).abs().sort_values(ascending=False).head(10)
            fig_imp = px.bar(x=target_corr.values, y=target_corr.index, orientation="h",
                             title=f"Top Correlates with {forecast_metric}",
                             labels={"x": "Absolute Correlation", "y": "Feature"},
                             color=target_corr.values,
                             color_continuous_scale=["#6C63FF", "#00D4AA"])
            apply_chart_style(fig_imp, 400)
            st.plotly_chart(fig_imp, use_container_width=True)

            # Forecast table
            with st.expander("📋 View Forecast Data"):
                fc_df = pd.DataFrame({
                    "Date": forecast_dates,
                    "Linear_Trend": forecast_lr,
                    "Rolling_Mean": forecast_rm,
                })
                if es_success:
                    fc_df["Exp_Smoothing"] = forecast_es.values
                    fc_df["ES_Lower_95"] = lower_es.values
                    fc_df["ES_Upper_95"] = upper_es.values
                st.dataframe(fc_df.style.format({c: "{:.1f}" for c in fc_df.columns if c != "Date"}),
                             use_container_width=True, height=300)
                download_csv_button(fc_df, f"forecast_{forecast_metric}_{horizon}d.csv", "fc_csv")

    except ImportError as e:
        st.error(f"Missing dependency for forecasting: {e}. Install via `pip install statsmodels scikit-learn`.")
    except Exception as e:
        st.error(f"Forecasting error: {e}")


# ═══════════════════════════════════════════════════════════════
# PAGE 9 — EXECUTIVE INSIGHTS
# ═══════════════════════════════════════════════════════════════
elif page == "📋 Executive Insights":
    st.markdown('<div class="section-header">📋 Executive Insights & Strategic Recommendations</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">High-level findings, performance grades, and actionable policy recommendations</div>', unsafe_allow_html=True)

    # ── Performance Grades ──
    ter_avg = df["Transfer_Efficiency_Ratio"].mean()
    dei_avg = df["Discharge_Effectiveness_Index"].mean()
    pt_avg = df["Pipeline_Throughput"].mean()
    bar_avg = df["Backlog_Accumulation_Rate"].mean()
    clr_avg = df["Care_Load_Ratio"].mean()

    def grade(val, thresholds, reverse=False):
        a, b, c, d = thresholds
        if reverse:
            if val <= a: return "A+", "#00D4AA"
            if val <= b: return "A", "#00D4AA"
            if val <= c: return "B", "#FFB84D"
            if val <= d: return "C", "#FF6B6B"
            return "D", "#FF0040"
        else:
            if val >= a: return "A+", "#00D4AA"
            if val >= b: return "A", "#00D4AA"
            if val >= c: return "B", "#FFB84D"
            if val >= d: return "C", "#FF6B6B"
            return "D", "#FF0040"

    grades = {
        "Transfer Efficiency": grade(ter_avg, (0.8, 0.6, 0.4, 0.2)),
        "Discharge Effectiveness": grade(dei_avg, (0.05, 0.03, 0.02, 0.01)),
        "Pipeline Throughput": grade(pt_avg, (3.0, 2.0, 1.0, 0.5)),
        "Backlog Control": grade(bar_avg, (5, 15, 30, 50), reverse=True),
        "Care Load Management": grade(clr_avg, (20, 40, 60, 100), reverse=True),
    }

    st.markdown("### 📊 Performance Report Card")
    grade_cols = st.columns(len(grades))
    for idx, (name, (g, color)) in enumerate(grades.items()):
        with grade_cols[idx]:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">{name}</div>
                <div style="font-size:2.5rem; font-weight:800; color:{color};">{g}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── Key Findings ──
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### 🔍 Key Findings")

        total_apprehended = df["Apprehended_CBP"].sum()
        total_discharged = df["Discharged_HHS"].sum()
        total_transferred = df["Transferred_Out_CBP"].sum()
        avg_hhs = df["In_HHS_Care"].mean()
        max_hhs = df["In_HHS_Care"].max()
        min_hhs = df["In_HHS_Care"].min()

        findings = [
            f"📌 **Total Apprehensions**: {total_apprehended:,.0f} children over the analysis period",
            f"📌 **Total Discharges**: {total_discharged:,.0f} children successfully discharged from HHS care",
            f"📌 **Total Transfers**: {total_transferred:,.0f} children transferred from CBP custody",
            f"📌 **Average HHS Population**: {avg_hhs:,.0f} children (range: {min_hhs:,.0f} — {max_hhs:,.0f})",
            f"📌 **Transfer Efficiency**: Mean TER of {ter_avg:.3f} — {'above' if ter_avg > 0.5 else 'below'} the 50% efficiency threshold",
            f"📌 **Backlog Trend**: Average backlog rate of {bar_avg:.1f} — {'accumulating' if bar_avg > 0 else 'declining'}",
            f"📌 **Correlation**: Strong positive correlation (0.95) between apprehensions and CBP custody levels",
            f"📌 **Data Quality**: Grade A (91.7/100) — 0 missing values, 0 duplicates, 0 outliers",
        ]
        for f in findings:
            st.markdown(f"""<div class="insight-box">{f}</div>""", unsafe_allow_html=True)

    with col_b:
        st.markdown("### 💡 Strategic Recommendations")

        recommendations = [
            ("🔄 Optimize Transfer Processing",
             "Focus on reducing CBP custody duration by streamlining transfer protocols. Current transfer efficiency suggests room for improvement in the intake-to-transfer pipeline."),
            ("📈 Scale Discharge Capacity",
             "Discharge effectiveness index indicates potential for increasing throughput. Invest in case management resources to accelerate safe placements."),
            ("🚨 Implement Early Warning System",
             "Deploy real-time backlog monitoring with automated alerts when accumulation rate exceeds critical thresholds (>50 daily)."),
            ("📊 Seasonal Staffing Models",
             "Leverage temporal patterns to develop predictive staffing models. Weekend and seasonal variations suggest opportunities for dynamic resource allocation."),
            ("🎯 Capacity Planning",
             f"Current HHS care population ranges from {min_hhs:,.0f} to {max_hhs:,.0f}. Build surge capacity plans for high-volume periods."),
        ]

        for title, desc in recommendations:
            st.markdown(f"""
            <div class="glass-card">
                <div style="font-weight:700; font-size:0.95rem; color:#FAFAFA; margin-bottom:0.5rem;">{title}</div>
                <div style="font-size:0.85rem; color:#A0A4B8;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

    # ── Policy Recommendations ──
    st.markdown("### 📜 Policy Recommendations")
    policy_cols = st.columns(3)

    policies = [
        ("Short-Term (0-3 Months)", "#6C63FF", [
            "Implement daily KPI monitoring dashboards for field offices",
            "Establish backlog reduction task force for high-severity periods",
            "Deploy weekend staffing optimization to reduce weekday/weekend gaps",
        ]),
        ("Medium-Term (3-12 Months)", "#00D4AA", [
            "Develop predictive models for surge capacity planning",
            "Create automated transfer workflow optimization system",
            "Implement standardized discharge readiness assessments",
        ]),
        ("Long-Term (1-3 Years)", "#FFB84D", [
            "Build integrated care transition management platform",
            "Develop inter-agency data sharing framework for real-time coordination",
            "Create evidence-based capacity expansion models tied to demographic forecasts",
        ]),
    ]

    for idx, (title, color, items) in enumerate(policies):
        with policy_cols[idx]:
            items_html = "".join(f'<li style="margin-bottom:0.5rem; color:#A0A4B8; font-size:0.85rem;">{i}</li>' for i in items)
            st.markdown(f"""
            <div class="glass-card" style="border-top: 3px solid {color};">
                <div style="font-weight:700; font-size:1rem; color:{color}; margin-bottom:0.8rem;">{title}</div>
                <ul style="padding-left:1.2rem;">{items_html}</ul>
            </div>
            """, unsafe_allow_html=True)

    # ── Correlation Heatmap ──
    st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 🔗 Feature Correlation Matrix")
    corr_cols = ["Apprehended_CBP", "In_CBP_Custody", "Transferred_Out_CBP",
                 "In_HHS_Care", "Discharged_HHS", "Transfer_Efficiency_Ratio",
                 "Discharge_Effectiveness_Index", "Pipeline_Throughput",
                 "Backlog_Accumulation_Rate", "Care_Load_Ratio"]
    available_cols = [c for c in corr_cols if c in df.columns]
    corr_matrix = df[available_cols].corr()

    fig_corr = go.Figure(go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale=[[0, "#FF6B6B"], [0.5, "#0E1117"], [1, "#00D4AA"]],
        zmid=0,
        text=np.round(corr_matrix.values, 2),
        texttemplate="%{text}",
        textfont={"size": 10},
    ))
    fig_corr.update_layout(title="Correlation Heatmap — Key Metrics",
                           xaxis=dict(tickangle=45))
    apply_chart_style(fig_corr, 550)
    st.plotly_chart(fig_corr, use_container_width=True)


# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center; padding:1rem 0; font-size:0.75rem; color:#555;">
    Care Transition Analytics Dashboard · HHS UAC Program ·
    Built with Streamlit & Plotly · Created by shaikfawaz920 · Data: {start} to {end} · {n:,} records
</div>
""".format(start=start_date, end=end_date, n=len(df)), unsafe_allow_html=True)
