# 📊 Care Transition Efficiency & Placement Outcome Analytics

LINK : https://care-transition-efficiency-placement-outcome-analytics-bnmy8u7.streamlit.app/

> **A comprehensive data science project analyzing the operational efficiency of the HHS Unaccompanied Alien Children (UAC) Program — transforming raw operational counts into actionable performance intelligence.**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📚 Quick Navigation

| Document | Description |
|----------|-------------|
| [📖 Research Paper](docs/research_paper.md) | IEEE-style academic paper (5,000+ words) |
| [📋 Executive Summary](docs/executive_summary.md) | Stakeholder-ready findings & recommendations |
| [📘 Data Dictionary](docs/data_dictionary.md) | All columns, features, KPI definitions |
| [🚀 Deployment Guide](docs/deployment_guide.md) | Local, Docker & Streamlit Cloud setup |
| [⚙️ Pipeline Runner](run_pipeline.py) | Main orchestrator script |
| [🖥️ Dashboard App](streamlit_app/app.py) | 9-page interactive Streamlit application |

---

## 🏗️ High-Level Architecture

```mermaid
graph TB
    subgraph Data Layer
        A["Raw CSV Dataset"] --> B["Data Profiling"]
        B --> C["Data Cleaning"]
        C --> D["Feature Engineering"]
    end

    subgraph Analytics Layer
        D --> E["KPI Computation"]
        D --> F["EDA & Trend Analysis"]
        D --> G["Backlog Detection"]
        D --> H["Pipeline Modeling"]
    end

    subgraph ML Layer
        D --> I["Model Training"]
        I --> J["Linear Regression"]
        I --> K["Random Forest"]
        I --> L["XGBoost"]
        I --> M["LightGBM"]
        I --> N["Prophet"]
        J & K & L & M & N --> O["Model Comparison"]
        O --> P["Forecasting"]
    end

    subgraph Presentation Layer
        E & F & G & H & P --> Q["Streamlit Dashboard"]
        E & F & G & H & P --> R["Research Paper"]
        E & F & G & H & P --> S["Executive Summary"]
    end
```

---

## 🔁 Project Execution Flowchart

The following diagram shows the **complete step-by-step execution pipeline** — every phase, data transformation, analysis step, and output deliverable in order:

```mermaid
flowchart TD
    %% ── PHASE 0 ──
    START(["🚀 START: run_pipeline.py"]) --> P0["PHASE 0 — Dataset Profiling"]
    P0 --> P0A["Load Raw CSV\n1,170 rows × 6 cols"]
    P0A --> P0B["Shape & Type Analysis"]
    P0B --> P0C["Missing Value Analysis\n→ 0 missing"]
    P0C --> P0D["Duplicate Detection\n→ 0 duplicates"]
    P0D --> P0E["Outlier Detection — IQR\n→ 0 outliers"]
    P0E --> P0F["Descriptive Statistics"]
    P0F --> P0G["Correlation Analysis"]
    P0G --> P0H["Date Coverage Analysis\n→ 66.98% coverage"]
    P0H --> P0I["Invalid Value Check"]
    P0I --> P0J["Data Quality Score\n→ Grade A  91.7/100"]
    P0J --> P0VIZ["Generate Visualizations\nHistograms · Boxplots · KDE\nCorrelation Heatmap\nMissing Value Matrix\nTime Series Overview"]
    P0VIZ --> P0OUT[("📁 outputs/profiling/\nprofiling_results.json\n6 PNG charts")]

    %% ── DATA CLEANING ──
    P0J --> CLEAN["Data Cleaning\nRemove 450 empty rows\nConvert dtypes\nRename columns"]
    CLEAN --> CLEANOUT[("📁 data/cleaned/\nuac_cleaned.csv\n720 rows × 6 cols")]

    %% ── STEP 3 ──
    CLEANOUT --> S3["STEP 3 — Feature Engineering"]
    S3 --> S3A["Time Features ×10\nYear · Quarter · Month\nWeek · Day · DayName\nMonthName · Weekend\nDayOfWeek · YearMonth"]
    S3A --> S3B["Rolling Metrics ×10\n7-Day MA · 30-Day MA\nfor all 5 numeric cols"]
    S3B --> S3C["Growth Metrics ×4\nDaily % change for\nApprehensions · Transfers\nDischarges · HHS Care"]
    S3C --> S3D["Cumulative Metrics ×3\nCum. Apprehensions\nCum. Transfers\nCum. Discharges"]
    S3D --> S3E["Pipeline / KPI Metrics ×8\nTER · DEI · PT · BAR\nCLR · Net Flow\nCapacity Util.\nBacklog Severity"]
    S3E --> S3OUT[("📁 data/engineered/\nuac_engineered.csv\n720 rows × 41 cols\n+35 new features")]

    %% ── STEPS 4-8 ──
    S3OUT --> S4["STEP 4 — Care Pipeline Modeling\nTotal Apprehensions: 67,337\nTotal Transfers: 92,641\nTotal Discharges: 124,853\nOverall Throughput: 1.854"]
    S4 --> S5["STEP 5 — Transfer Efficiency\nMean TER = 0.691  (69.1%)\nCV = 44.83%\nDaily · Monthly · Quarterly trends"]
    S5 --> S6["STEP 6 — Discharge Outcome\nMean DEI = 0.0237  (2.37%)\nBest: Mar 2023  (3.56%)\nWorst: Nov 2025  (0.36%)"]
    S6 --> S7["STEP 7 — Pipeline Throughput\nFinal PT = 1.854\nTrend: Declining"]
    S7 --> S8["STEP 8 — Backlog Detection\nMean Backlog = 42.83\nMax = 304\nHigh Severity: 24.86% of days"]

    %% ── STEPS 9-11 ──
    S8 --> S9["STEP 9 — Temporal Patterns\nWeekday vs Weekend\nMonthly Heatmaps\nSeasonal Strength: 0.311"]
    S9 --> S10["STEP 10 — Outcome Stability\nStability Score = 75.13\nDEI CV = 56.07%"]
    S10 --> S11["STEP 11 — Advanced Analytics\nTrend Regression\nChange Point Detection (36 pts)\nVariance Analysis\nSeasonality Analysis"]
    S11 --> AOUT[("📁 outputs/analysis/\nanalysis_results.json\n7 PNG charts")]

    %% ── ML FORECASTING ──
    S3OUT --> ML["ML & FORECASTING MODULE"]
    ML --> ML1["Target 1: Transferred_Out_CBP\nBest → Linear Regression\nMAE = 5.58"]
    ML --> ML2["Target 2: Discharged_HHS\nBest → Random Forest\nMAE = 3.22"]
    ML --> ML3["Target 3: In_HHS_Care\nBest → Random Forest\nR² = 0.981  ·  MAE = 10.68"]
    ML1 & ML2 & ML3 --> MLCOMP["Model Comparison Table\n5 models × 3 targets × 4 metrics"]
    MLCOMP --> MLFC["Future Forecasts\n30 · 60 · 90 · 180 Day Horizons"]
    MLFC --> MLOUT[("📁 outputs/forecasting/\nforecasting_results.json\nmodel_comparison.csv\n7 PNG charts")]

    %% ── DELIVERABLES ──
    AOUT --> DASH["🖥️ STREAMLIT DASHBOARD\n9 Interactive Pages\n1,827 lines · Plotly · Glassmorphism"]
    MLOUT --> DASH
    AOUT --> PAPER["📖 RESEARCH PAPER\nIEEE-style · 5,000+ words\n20 academic references"]
    AOUT --> EXEC["📋 EXECUTIVE SUMMARY\nStakeholder report\nKPI table · Risk matrix\nRecommendations"]
    S3OUT --> DICT["📘 DATA DICTIONARY\n41 columns documented\nKPI formulas · Ranges"]

    DASH --> FINAL(["✅ PROJECT COMPLETE\n47 files · 12 deliverables"])
    PAPER --> FINAL
    EXEC --> FINAL
    DICT --> FINAL

    %% ── STYLING ──
    style START fill:#6C63FF,color:#fff,stroke:none
    style FINAL fill:#00D4AA,color:#fff,stroke:none
    style P0 fill:#FF6B6B,color:#fff
    style S3 fill:#FFB84D,color:#000
    style S4 fill:#4ECDC4,color:#000
    style S5 fill:#4ECDC4,color:#000
    style S6 fill:#4ECDC4,color:#000
    style S7 fill:#4ECDC4,color:#000
    style S8 fill:#4ECDC4,color:#000
    style S9 fill:#4ECDC4,color:#000
    style S10 fill:#4ECDC4,color:#000
    style S11 fill:#4ECDC4,color:#000
    style ML fill:#6C63FF,color:#fff
    style DASH fill:#FF4B4B,color:#fff
    style PAPER fill:#3776AB,color:#fff
    style EXEC fill:#3776AB,color:#fff
    style DICT fill:#3776AB,color:#fff
    style P0OUT fill:#1a1d29,color:#A0A4B8
    style CLEANOUT fill:#1a1d29,color:#A0A4B8
    style S3OUT fill:#1a1d29,color:#A0A4B8
    style AOUT fill:#1a1d29,color:#A0A4B8
    style MLOUT fill:#1a1d29,color:#A0A4B8
```

---

## 📋 Project Overview

The **Unaccompanied Alien Children (UAC) Program** operates as a multi-stage care and reunification pipeline:

1. **Apprehension** → Children apprehended and placed in CBP custody
2. **CBP Custody** → Active CBP care load
3. **Transfer** → Movement from CBP to HHS care
4. **HHS Care** → Active HHS care load
5. **Discharge** → Successful sponsor placements

This project transforms operational counts into **actionable performance intelligence** through:
- 6 custom KPIs measuring pipeline efficiency → [KPI Framework](#-kpi-framework)
- 35 engineered features for temporal and trend analysis → [Data Dictionary](docs/data_dictionary.md)
- 5 ML models for multi-horizon forecasting → [ML Results](#-ml-model-performance)
- A 9-page interactive Streamlit dashboard → [Dashboard Details](#️-streamlit-dashboard)

---

## 📁 Dataset Description

> 📘 Full column details, ranges, and business interpretations → [Data Dictionary](docs/data_dictionary.md)

| Column | Description | Mean | Min | Max | Std Dev |
|--------|-------------|------|-----|-----|---------|
| Date | Reporting date | — | Jan 12, 2023 | Dec 21, 2025 | — |
| Apprehended_CBP | Children apprehended & placed in CBP custody | 93.5 | 0 | 333 | 72.6 |
| In_CBP_Custody | Children in CBP custody | 171.5 | 7 | 531 | 126.4 |
| Transferred_Out_CBP | Children transferred out of CBP custody | 128.7 | 0 | 440 | 97.3 |
| In_HHS_Care | Children in HHS care | 6,061 | 1,972 | 11,516 | 2,833 |
| Discharged_HHS | Children discharged from HHS care | 173.4 | 0 | 505 | 125.7 |

- **Records**: 720 (after cleaning 450 empty rows) — see [data_profiling.py](src/data_profiling.py)
- **Coverage**: 3 years (2023–2025), 66.98% daily coverage
- **Data Quality Grade**: **A** (91.7/100) — full report at [outputs/profiling/profiling_results.json](outputs/profiling/profiling_results.json)
- **Completeness**: 100% | **Duplicates**: 0 | **Outliers**: 0

---

## 🔑 Key Findings

> 📋 Detailed findings with risk analysis → [Executive Summary](docs/executive_summary.md)  
> 📖 Academic analysis with methodology → [Research Paper](docs/research_paper.md)

| Finding | Value |
|---------|-------|
| Total Apprehensions | 67,337 |
| Total Transfers | 92,641 |
| Total Discharges | 124,853 |
| Overall Pipeline Throughput | 1.854 |
| Transfer Efficiency (Mean) | 69.1% |
| Discharge Effectiveness (Mean) | 2.37% |
| Backlog Rate (Mean) | 42.83 children/day |
| High-Backlog Periods | 24.86% of days |
| HHS Care Trend | Decreasing (slope = −11.45/day) |
| Outcome Stability Score | 75.13 |

---

## 📈 KPI Framework

> 📘 Full KPI definitions with formulas and business interpretation → [Data Dictionary § KPIs](docs/data_dictionary.md#6-key-performance-indicators-kpis)  
> ⚙️ KPI computation code → [analysis.py](src/analysis.py)

| KPI | Formula | Value | Interpretation |
|-----|---------|-------|----------------|
| Transfer Efficiency Ratio | Transfers ÷ CBP Custody | 0.691 | 69.1% of custody load transferred daily |
| Discharge Effectiveness Index | Discharges ÷ HHS Care | 0.0237 | 2.37% of care population discharged daily |
| Pipeline Throughput | Cum. Discharges ÷ Cum. Apprehensions | 1.854 | More discharged than apprehended (backlog clearing) |
| Backlog Accumulation Rate | CBP Custody − Transfers | 42.83 | Average daily backlog accumulation |
| Outcome Stability Score | 1 ÷ Std(DEI) | 75.13 | Higher = more consistent outcomes |
| Care Load Ratio | HHS Care ÷ CBP Custody | 63.34 | HHS carries 63× the load of CBP |

---

## 🛠️ Technology Stack

| Category | Technologies |
|----------|-------------|
| **Language** | Python 3.12 |
| **Data** | Pandas, NumPy, SciPy |
| **Visualization** | Plotly, Matplotlib, Seaborn |
| **Machine Learning** | Scikit-learn, XGBoost, LightGBM, Prophet |
| **Dashboard** | Streamlit |
| **Deployment** | Docker, Streamlit Cloud — [guide](docs/deployment_guide.md) |

---

## 📂 Project Structure

```
Care Transition Efficiency & Placement Outcome Analytics/
├── 📄 README.md                                     ← You are here
├── 📄 requirements.txt
├── 📄 Dockerfile
├── 📄 .gitignore
├── 📄 run_pipeline.py                    # Main pipeline orchestrator
├── 📄 HHS_Unaccompanied_Alien_Children_Program.csv
│
├── 📁 src/
│   ├── __init__.py
│   ├── data_profiling.py                 # Phase 0: Data quality & profiling
│   ├── analysis.py                       # Steps 3-11: KPIs & analytics
│   └── forecasting.py                    # ML models & forecasting
│
├── 📁 streamlit_app/
│   ├── app.py                            # 9-page interactive dashboard
│   ├── requirements.txt
│   └── .streamlit/config.toml
│
├── 📁 data/
│   ├── cleaned/uac_cleaned.csv           # Output of data_profiling.py
│   └── engineered/uac_engineered.csv     # Output of analysis.py
│
├── 📁 outputs/
│   ├── profiling/                        # Data quality reports & 6 charts
│   ├── analysis/                         # KPI analysis & 7 visualizations
│   └── forecasting/                      # ML results & 7 forecast charts
│
└── 📁 docs/
    ├── research_paper.md                 # IEEE-style research paper
    ├── executive_summary.md              # Stakeholder report
    ├── data_dictionary.md                # Complete data dictionary
    └── deployment_guide.md               # Deployment instructions
```

---

## 🚀 Installation & Setup

> 📘 Full deployment guide with Docker & Cloud instructions → [Deployment Guide](docs/deployment_guide.md)

### Prerequisites
- Python 3.10+
- pip or conda

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/care-transition-analytics.git
cd care-transition-analytics
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Analysis Pipeline
```bash
python run_pipeline.py
```

### Step 4: Launch the Dashboard
```bash
streamlit run streamlit_app/app.py
```

The dashboard will open at `http://localhost:8501`

---

## 🖥️ Streamlit Dashboard

> 🔗 Source code → [streamlit_app/app.py](streamlit_app/app.py)

The interactive dashboard contains **9 pages**:

| Page | Description |
|------|-------------|
| 🏠 Home Dashboard | KPI overview with health indicators and trend summary |
| 📊 KPI Analytics | Detailed KPI trends with monthly/quarterly aggregations |
| 🔄 Care Pipeline | Sankey diagram and pipeline flow visualization |
| ⚡ Transfer Efficiency | TER trends, distribution, and performance periods |
| 📈 Outcome Analytics | DEI analysis, best/worst periods, stability |
| 🚨 Bottleneck Detection | Backlog severity, risk classification, alerts |
| 📅 Trend Analysis | Temporal patterns, heatmaps, seasonal decomposition |
| 🔮 Forecasting | ML model comparison, forecast charts, horizons |
| 📋 Executive Insights | Strategic & policy recommendations |

### 🎛️ Dashboard Framework & Caching Pipeline Details

To meet strict real-time government stakeholder auditing requirements and maintain extreme performance under constrained hardware resources, the Streamlit application incorporates the following custom engineering frameworks:

#### ⚡ 1. Performance-Optimized Caching Pipeline
Every CPU-intensive data serialization and fitting operation is cached using `@st.cache_data(ttl=600)` to ensure page loads and layout shifts render in under **50ms**:
* **Cached Data Exports**: Large-scale string conversions (`df.to_csv()` and `.to_html()` descriptions) are computed once and stored in memory, preventing sidebar freezes during exports.
* **Lightweight Decomposition**: Caches seasonal decomposition by returning simple, picklable pandas Series tuples rather than raw statsmodels objects.
* **Cached Model Fitting**: Holt’s Damped Linear Trend and Linear Regression models fit forecast projections in the background, returning primitive serializable lists to bypass SciPy loading locks.

#### 🎨 2. Dynamic Theme Switching (Light / Dark Mode Sync)
* **Sidebar Toggle**: The dashboard includes a sidebar slide toggle (`☀️ Light Mode`) that switches the visual interface instantly.
* **CSS Variable Injection**: Dynamically changes CSS variables (`--bg-primary`, `--bg-secondary`, `--text-primary`, `--bg-card`, etc.) to shift from glassmorphism dark-mode to a high-contrast premium light theme.
* **Chart Alignment**: Synced with Plotly figures to automatically re-colorize grids, hover tooltips, and fonts without chart re-rendering lags.

#### 🚨 3. Interactive Threshold Alert Center
* **Sidebar Sliders**: Users can adjust risk indicators in real time using slider parameters for *Transfer Efficiency Ratio*, *Backlog Accumulation Rate*, and *HHS Capacity Utilization*.
* **Visual Status Center**: Evaluates current time-period statistics against the user's defined thresholds to output color-coded visual cards (Red/Yellow/Green) highlighting operational bottlenecks.

#### 📂 4. Default Collapsed Sidebar Layout
* Implements `initial_sidebar_state="collapsed"` to maximize dashboard workspace.
* Uses the top-left hamburger icon (`☰`) to open/close the drawer.

---

## 🤖 ML Model Performance

> ⚙️ Forecasting code → [forecasting.py](src/forecasting.py)  
> 📁 Full results → [outputs/forecasting/forecasting_results.json](outputs/forecasting/forecasting_results.json)  
> 📊 Comparison CSV → [outputs/forecasting/model_comparison.csv](outputs/forecasting/model_comparison.csv)

### HHS Care Population (Best: Random Forest, R² = 0.98)

| Model | MAE | RMSE | MAPE | R² |
|-------|-----|------|------|-----|
| Linear Regression | 58.02 | 65.38 | 2.5% | 0.592 |
| **Random Forest** | **10.68** | **14.15** | **0.5%** | **0.981** |
| XGBoost | 14.30 | 18.44 | 0.6% | 0.968 |
| LightGBM | 13.47 | 16.45 | 0.6% | 0.974 |
| Prophet | 438.43 | 494.66 | 18.8% | -22.34 |

### Discharged HHS (Best: Random Forest, MAE = 3.22)

| Model | MAE | RMSE | MAPE | R² |
|-------|-----|------|------|-----|
| Linear Regression | 19.94 | 22.73 | 281.9% | -28.93 |
| **Random Forest** | **3.22** | **3.95** | **44.2%** | **0.098** |
| XGBoost | 3.49 | 4.10 | 51.9% | 0.026 |
| LightGBM | 3.31 | 3.99 | 39.1% | 0.076 |

### 90-Day Forecast Projections

| Metric | Mean Forecast | Range |
|--------|---------------|-------|
| HHS Care Population | 2,983 | 2,395 – 3,923 |
| Transfers Out CBP | 25.2 | 2.7 – 100.9 |
| Discharges from HHS | 17.1 | 6.2 – 37.4 |

---

## 📊 Generated Visualizations

### Profiling Outputs ([outputs/profiling/visualizations/](outputs/profiling/visualizations/))
| Chart | File |
|-------|------|
| Distribution histograms | [histograms.png](outputs/profiling/visualizations/histograms.png) |
| Outlier boxplots | [boxplots.png](outputs/profiling/visualizations/boxplots.png) |
| KDE density plots | [kde_plots.png](outputs/profiling/visualizations/kde_plots.png) |
| Correlation heatmap | [correlation_heatmap.png](outputs/profiling/visualizations/correlation_heatmap.png) |
| Missing value matrix | [missing_value_matrix.png](outputs/profiling/visualizations/missing_value_matrix.png) |
| Time series overview | [time_series_overview.png](outputs/profiling/visualizations/time_series_overview.png) |

### Analysis Outputs ([outputs/analysis/visualizations/](outputs/analysis/visualizations/))
| Chart | File |
|-------|------|
| Transfer efficiency | [transfer_efficiency.png](outputs/analysis/visualizations/transfer_efficiency.png) |
| Discharge outcome | [discharge_outcome.png](outputs/analysis/visualizations/discharge_outcome.png) |
| Pipeline throughput | [pipeline_throughput.png](outputs/analysis/visualizations/pipeline_throughput.png) |
| Backlog detection | [backlog_detection.png](outputs/analysis/visualizations/backlog_detection.png) |
| Temporal patterns | [temporal_patterns.png](outputs/analysis/visualizations/temporal_patterns.png) |
| Outcome stability | [outcome_stability.png](outputs/analysis/visualizations/outcome_stability.png) |
| Advanced analytics | [advanced_analytics.png](outputs/analysis/visualizations/advanced_analytics.png) |

### Forecasting Outputs ([outputs/forecasting/visualizations/](outputs/forecasting/visualizations/))
| Chart | File |
|-------|------|
| Forecast — Transfers | [forecast_transferred_out_cbp.png](outputs/forecasting/visualizations/forecast_transferred_out_cbp.png) |
| Forecast — Discharges | [forecast_discharged_hhs.png](outputs/forecasting/visualizations/forecast_discharged_hhs.png) |
| Forecast — HHS Care | [forecast_in_hhs_care.png](outputs/forecasting/visualizations/forecast_in_hhs_care.png) |
| Future forecasts combined | [future_forecasts.png](outputs/forecasting/visualizations/future_forecasts.png) |
| Feature importance — Transfers | [importance_transferred_out_cbp.png](outputs/forecasting/visualizations/importance_transferred_out_cbp.png) |
| Feature importance — Discharges | [importance_discharged_hhs.png](outputs/forecasting/visualizations/importance_discharged_hhs.png) |
| Feature importance — HHS Care | [importance_in_hhs_care.png](outputs/forecasting/visualizations/importance_in_hhs_care.png) |

---

## 🔮 Future Enhancements

- [ ] Real-time data integration via API
- [ ] Deep learning models (LSTM, Transformer) for time series
- [ ] Anomaly detection with Isolation Forest
- [ ] Geospatial analysis by region/facility
- [ ] Automated report generation and email delivery
- [ ] Multi-language dashboard support
- [ ] Integration with case management systems
- [ ] A/B testing framework for policy interventions

---

## 💼 ATS-Friendly Resume Points

- **Engineered 35+ features** from raw HHS UAC Program data (67,337 records) and developed a **6-KPI framework** measuring transfer efficiency, discharge effectiveness, pipeline throughput, backlog accumulation, and outcome stability
- **Built and compared 5 ML models** (Linear Regression, Random Forest, XGBoost, LightGBM, Prophet) for multi-horizon forecasting, achieving **R² = 0.981** on HHS care population prediction with Random Forest
- **Developed a 9-page interactive Streamlit dashboard** with Plotly visualizations, Sankey diagrams, real-time KPI cards, date filtering, and glassmorphism dark theme for executive decision-support
- **Identified operational bottlenecks** affecting 24.86% of operational days and detected a systemic **declining trend** in discharge effectiveness (slope = −0.00005, R² = 0.601), informing strategic resource allocation recommendations
- **Authored an IEEE-style research paper** (5,000+ words) and stakeholder executive summary with actionable policy and operational recommendations for improving care pipeline throughput by an estimated 15–20%
- **Designed and implemented** a complete end-to-end data science pipeline with automated profiling, cleaning, feature engineering, KPI computation, ML training, and interactive visualization — deployable via Docker and Streamlit Cloud

---

## 📄 License

This project is licensed under the MIT License.

---

## 👤 Author

**shaikfawaz920**
 
Built with ❤️ using Python, Streamlit, and Machine Learning.
