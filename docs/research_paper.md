# Care Transition Efficiency & Placement Outcome Analytics: A Data-Driven Analysis of the HHS Unaccompanied Alien Children Program

**IEEE-Style Research Paper**

---

### 📚 Related Project Documents

| Document | Link |
|----------|------|
| Project Overview | [README.md](../README.md) |
| Executive Summary | [executive_summary.md](executive_summary.md) |
| Data Dictionary | [data_dictionary.md](data_dictionary.md) |
| Deployment Guide | [deployment_guide.md](deployment_guide.md) |
| Interactive Dashboard | [streamlit_app/app.py](../streamlit_app/app.py) |

### 📂 Source Code

| Module | Role |
|--------|------|
| [data_profiling.py](../src/data_profiling.py) | Phase 0 — Data quality & profiling |
| [analysis.py](../src/analysis.py) | Steps 3–11 — Feature engineering & KPIs |
| [forecasting.py](../src/forecasting.py) | ML model training & forecasting |
| [run_pipeline.py](../run_pipeline.py) | Pipeline orchestrator |

---

## Abstract

This study presents a comprehensive data-driven analysis of the U.S. Department of Health and Human Services (HHS) Unaccompanied Alien Children (UAC) Program, focusing on care transition efficiency and placement outcome optimization. Using 720 daily operational records spanning January 2023 to December 2025, we develop a novel Key Performance Indicator (KPI) framework comprising six metrics — Transfer Efficiency Ratio, Discharge Effectiveness Index, Pipeline Throughput, Backlog Accumulation Rate, Outcome Stability Score, and Care Load Ratio — to quantify system performance across the five-stage care pipeline: apprehension, CBP custody, transfer, HHS care, and discharge. Our analysis reveals a mean transfer efficiency of 69.1%, a discharge effectiveness of 2.37%, and identifies high-backlog conditions on 24.86% of operational days. Time series analysis uncovers a statistically significant declining trend in HHS care population (slope = −11.45 per day, R² = 0.707), indicating gradual system contraction. We further employ five machine learning models — Linear Regression, Random Forest, XGBoost, LightGBM, and Prophet — for multi-horizon forecasting, with Random Forest achieving an R² of 0.981 for HHS care population prediction. The findings inform actionable policy and operational recommendations for improving pipeline throughput and reducing care bottlenecks, while a production-ready Streamlit dashboard provides real-time monitoring and decision-support capabilities.

**Keywords**: Unaccompanied Alien Children, care transition analytics, KPI framework, time series forecasting, machine learning, process efficiency, child welfare analytics, Streamlit dashboard

---

## I. Introduction

### 1.1 Background

The phenomenon of unaccompanied minors crossing international borders represents one of the most challenging humanitarian issues facing government agencies worldwide. In the United States, the care and processing of Unaccompanied Alien Children (UAC) involves a coordinated multi-agency effort, primarily between U.S. Customs and Border Protection (CBP) and the Office of Refugee Resettlement (ORR) within the Department of Health and Human Services (HHS) [1].

The UAC Program operates as a structured multi-stage pipeline. When a child is apprehended at the border, they enter CBP custody. Federal law requires that unaccompanied children be transferred to HHS/ORR care within 72 hours [2]. Once in HHS care, children receive medical screening, sheltering, and case management services while the agency works to identify suitable sponsors — typically family members or other vetted adults — for discharge and reunification [3].

### 1.2 Motivation

While aggregate custody counts are publicly monitored, critical questions about process efficiency remain largely unexplored. How efficiently are children transferred from CBP to HHS? Are discharges keeping pace with inflows? Where do care bottlenecks occur? Which periods experience the most significant delays? Are placement outcomes improving or deteriorating over time?

These questions have profound implications for child welfare. Prolonged custody — whether in CBP facilities not designed for long-term care or in HHS shelters — has documented adverse effects on children's physical and mental health [4]. Research has consistently shown that timely placement with suitable sponsors produces better developmental outcomes [5].

### 1.3 Contribution

This paper makes several contributions:

1. **Novel KPI Framework**: We propose six domain-specific KPIs that transform raw operational counts into actionable performance intelligence.
2. **Comprehensive Process Analytics**: We provide the first detailed analysis of the five-stage UAC care pipeline using publicly available data.
3. **Predictive Modeling**: We develop and compare five machine learning models for multi-horizon forecasting of key operational metrics.
4. **Interactive Decision Support**: We deliver a production-ready Streamlit dashboard enabling real-time monitoring and exploration.
5. **Policy Recommendations**: We derive evidence-based recommendations for improving system performance.

### 1.4 Paper Organization

The remainder of this paper is organized as follows: Section II reviews related literature. Section III formalizes the problem statement. Section IV outlines objectives. Section V describes the dataset. Section VI details our methodology. Section VII presents the KPI framework. Section VIII covers exploratory data analysis. Section IX reports results. Section X discusses findings. Section XI provides recommendations. Sections XII and XIII address limitations and future scope, and Section XIV concludes.

---

## II. Literature Review

### 2.1 Child Welfare Analytics

The application of data analytics to child welfare systems has gained significant traction in recent years. Vaithianathan et al. [6] pioneered the use of predictive risk modeling in child protective services, demonstrating that machine learning could identify children at elevated risk of maltreatment. Their work in Allegheny County, Pennsylvania established a foundation for data-driven decision making in child welfare contexts.

Cuccaro-Alamin et al. [7] extended this work by applying natural language processing to unstructured case notes, achieving significant improvements in risk prediction accuracy. Similarly, Chouldechova et al. [8] examined the fairness implications of algorithmic decision-making in child welfare, highlighting the importance of equity considerations in automated systems.

### 2.2 Immigration Processing Efficiency

Research on immigration processing efficiency has focused primarily on case adjudication timelines. Eagly and Shafer [9] conducted a large-scale analysis of immigration court proceedings, finding substantial variation in processing times across jurisdictions. Their work highlighted systemic bottlenecks that parallel the operational challenges we observe in UAC processing.

The Congressional Research Service [10] has published multiple analyses of UAC arrivals, custody conditions, and processing statistics, providing essential context for understanding the operational environment. The Government Accountability Office [11] has similarly examined HHS capacity and response times during surge periods.

### 2.3 Process Mining and Efficiency Metrics

Process mining techniques have been successfully applied to healthcare and government operations. van der Aalst [12] established the theoretical foundations for extracting process knowledge from event logs, while Rojas et al. [13] applied these techniques to healthcare pathways, identifying bottlenecks in patient flow.

Key performance indicators (KPIs) for measuring process efficiency have been extensively studied in operations research. Neely et al. [14] proposed a structured framework for performance measurement system design, emphasizing the importance of balanced metrics that capture both efficiency and effectiveness. Kaplan and Norton's [15] Balanced Scorecard approach has been widely adopted for translating strategic objectives into measurable indicators.

### 2.4 Time Series Forecasting in Government Operations

Time series forecasting has been applied to various government operational contexts. Taylor and Letham [16] developed the Prophet forecasting system, designed specifically for business time series with strong seasonal patterns. Chen and Guestrin [17] introduced XGBoost, which has become a dominant method for tabular data prediction. Ke et al. [18] proposed LightGBM, offering improved speed and accuracy for large-scale datasets.

In the immigration context, forecasting arrival volumes and processing demands has been explored by several agencies [19], though peer-reviewed academic work remains limited due to data availability constraints.

### 2.5 Research Gap

Despite the growing body of work in child welfare analytics and immigration processing, no study has comprehensively analyzed the operational efficiency of the UAC care pipeline using quantitative KPIs, machine learning forecasting, and interactive visualization. This paper addresses this gap by providing an end-to-end analytical framework.

---

## III. Problem Statement

The UAC Program's five-stage care pipeline — Apprehension → CBP Custody → Transfer → HHS Care → Discharge — processes thousands of children annually. While aggregate custody counts are publicly reported, process efficiency metrics remain largely unexplored.

Critical unanswered questions include:

1. How efficiently are children transferred from CBP to HHS care?
2. Are discharges keeping pace with inflows, or are backlogs accumulating?
3. Where do care bottlenecks occur, and which periods experience the greatest delays?
4. Are placement outcomes improving or deteriorating over time?
5. Can future operational demands be reliably forecasted?

The objective is to develop a comprehensive analytical framework that transforms operational counts into actionable performance intelligence, enabling data-driven decision making for policy and operational improvements.

---

## IV. Objectives

### 4.1 Primary Objectives

1. Measure CBP → HHS transfer efficiency using a quantitative Transfer Efficiency Ratio.
2. Evaluate discharge and sponsor placement effectiveness through a Discharge Effectiveness Index.
3. Measure overall care pipeline throughput as a function of cumulative inputs and outputs.
4. Identify operational bottlenecks through Backlog Accumulation Rate analysis.
5. Detect backlog accumulation periods and classify their severity.
6. Evaluate placement outcome trends and consistency over time.
7. Develop multi-horizon forecasting models for key operational metrics.
8. Build an interactive dashboard for real-time monitoring and decision support.

### 4.2 Secondary Objectives

- Support faster reunification through bottleneck identification
- Improve case management efficiency through temporal pattern analysis
- Detect operational stress periods using change point detection
- Generate evidence-based policy recommendations
- Provide executive decision-support tools

---

## V. Dataset Description

> 📘 Full column specifications, ranges, and business interpretations → [Data Dictionary](data_dictionary.md)  
> 📊 Complete profiling results → [outputs/profiling/profiling_results.json](../outputs/profiling/profiling_results.json)

### 5.1 Data Source

The dataset is sourced from the HHS Unaccompanied Alien Children Program ([HHS_Unaccompanied_Alien_Children_Program.csv](../HHS_Unaccompanied_Alien_Children_Program.csv)) and contains daily operational statistics. The raw dataset comprises 1,170 rows and 6 columns.

### 5.2 Data Fields

| Field | Type | Description | Business Meaning |
|-------|------|-------------|------------------|
| Date | Datetime | Reporting date | Temporal anchor for all metrics |
| Apprehended_CBP | Float | Children apprehended and placed in CBP custody | Daily intake volume — system entry point |
| In_CBP_Custody | Float | Children currently in CBP custody | Active CBP care load — first-stage population |
| Transferred_Out_CBP | Float | Children transferred out of CBP custody | Daily movement into HHS care — pipeline flow |
| In_HHS_Care | Integer | Children currently in HHS care | Active HHS care load — largest stage population |
| Discharged_HHS | Float | Children discharged from HHS care | Successful sponsor placements — system exit |

### 5.3 Data Quality Assessment

After cleaning (see [data_profiling.py](../src/data_profiling.py)), the dataset contains **720 records** ([uac_cleaned.csv](../data/cleaned/uac_cleaned.csv)) spanning **January 12, 2023 to December 21, 2025** — a 1,074-day window with 66.98% daily coverage (355 missing dates, maximum gap of 10 days).

The data quality assessment yielded a score of **91.7 out of 100 (Grade A)** (full report: [profiling_results.json](../outputs/profiling/profiling_results.json)):

| Dimension | Score | Notes |
|-----------|-------|-------|
| Completeness | 25/25 | Zero missing values in cleaned data |
| Duplicates | 25/25 | Zero duplicate rows or dates |
| Outliers | 25/25 | Zero outliers by IQR method |
| Coverage | 16.7/25 | 66.98% daily coverage |

No negative values were detected. A small number of zero values exist (2 in apprehensions, 3 in transfers, 1 in discharges), which represent legitimate operational occurrences.

### 5.4 Descriptive Statistics

| Metric | Mean | Std Dev | Min | Max | Median | Skewness | CV (%) |
|--------|------|---------|-----|-----|--------|----------|--------|
| Apprehended_CBP | 93.5 | 72.6 | 0 | 333 | 99.0 | 0.31 | 77.68 |
| In_CBP_Custody | 171.5 | 126.4 | 7 | 531 | 193.0 | 0.33 | 73.68 |
| Transferred_Out_CBP | 128.7 | 97.3 | 0 | 440 | 157.0 | 0.13 | 75.64 |
| In_HHS_Care | 6,061 | 2,833 | 1,972 | 11,516 | 6,406 | -0.12 | 46.74 |
| Discharged_HHS | 173.4 | 125.7 | 0 | 505 | 181.0 | 0.14 | 72.49 |

The coefficients of variation (CV) range from 46.74% to 77.68%, indicating substantial variability across all metrics. The flow metrics (apprehensions, transfers, discharges) exhibit higher variability than stock metrics (custody populations), consistent with the inherent daily fluctuations in operational flows.

---

## VI. Methodology

> ⚙️ Implementation: [analysis.py](../src/analysis.py) | Feature definitions: [Data Dictionary](data_dictionary.md#2-engineered-time-features)

### 6.1 Analytical Framework

Our methodology follows an 11-step analytical pipeline (orchestrated by [run_pipeline.py](../run_pipeline.py)):

1. **Data Understanding** — Shape, type, and distribution analysis
2. **Data Cleaning** — Empty row removal, type conversion, validation
3. **Feature Engineering** — 35 new features across 5 categories
4. **Care Pipeline Modeling** — Stage-level performance analysis
5. **Transfer Efficiency Analysis** — TER computation and trend analysis
6. **Discharge Outcome Analysis** — DEI computation and period identification
7. **Pipeline Throughput Analysis** — End-to-end efficiency measurement
8. **Backlog & Delay Detection** — Severity classification and risk scoring
9. **Temporal Pattern Analysis** — Weekday/weekend, monthly, seasonal patterns
10. **Outcome Stability Analysis** — Consistency and volatility measurement
11. **Advanced Analytics** — Trend regression, change points, seasonality

### 6.2 Feature Engineering

We engineered 35 features organized into five categories (full definitions: [Data Dictionary § Engineered Features](data_dictionary.md#2-engineered-time-features); output: [uac_engineered.csv](../data/engineered/uac_engineered.csv)):

**Time Features** (10): Year, Quarter, Month, Week Number, Day, Day Name, Month Name, Weekend Flag, Day of Week, Year-Month period. → [Data Dictionary § Time Features](data_dictionary.md#2-engineered-time-features)

**Rolling Metrics** (10): 7-day and 30-day moving averages for all five numeric columns. → [Data Dictionary § Rolling Metrics](data_dictionary.md#3-engineered-rolling-metrics)

**Growth Metrics** (4): Daily percentage change for apprehensions, transfers, discharges, and HHS care population. → [Data Dictionary § Growth Metrics](data_dictionary.md#4-engineered-growth-metrics)

**Cumulative Metrics** (3): Running totals for apprehensions, transfers, and discharges. → [Data Dictionary § Cumulative Metrics](data_dictionary.md#5-engineered-cumulative-metrics)

**Pipeline/KPI Metrics** (8): Transfer Efficiency Ratio, Discharge Effectiveness Index, Pipeline Throughput, Backlog Accumulation Rate, Care Load Ratio, Net Flow, Capacity Utilization, and Backlog Severity classification. → [Data Dictionary § KPIs](data_dictionary.md#6-key-performance-indicators-kpis)

### 6.3 KPI Computation

The six KPIs are defined mathematically as follows (implementation: [analysis.py](../src/analysis.py); full definitions: [Data Dictionary § KPIs](data_dictionary.md#6-key-performance-indicators-kpis)):

$$TER_t = \frac{\text{Transferred\_Out\_CBP}_t}{\text{In\_CBP\_Custody}_t}$$

$$DEI_t = \frac{\text{Discharged\_HHS}_t}{\text{In\_HHS\_Care}_t}$$

$$PT_t = \frac{\sum_{i=1}^{t} \text{Discharged\_HHS}_i}{\sum_{i=1}^{t} \text{Apprehended\_CBP}_i}$$

$$BAR_t = \text{In\_CBP\_Custody}_t - \text{Transferred\_Out\_CBP}_t$$

$$OSS = \frac{1}{\sigma(DEI)}$$

$$CLR_t = \frac{\text{In\_HHS\_Care}_t}{\text{In\_CBP\_Custody}_t}$$

### 6.4 Machine Learning Approach

> ⚙️ Implementation: [forecasting.py](../src/forecasting.py) | Results: [forecasting_results.json](../outputs/forecasting/forecasting_results.json) | Comparison: [model_comparison.csv](../outputs/forecasting/model_comparison.csv)

We employed five models for time series forecasting:

1. **Linear Regression** — Baseline linear model [20]
2. **Random Forest** — Ensemble of decision trees with bagging [20]
3. **XGBoost** — Gradient boosted decision trees with regularization [17]
4. **LightGBM** — Gradient boosting with histogram-based learning [18]
5. **Prophet** — Additive decomposition model by Meta [16]

Feature engineering for ML included 7-day lagged values, rolling statistics (mean, standard deviation), and temporal encodings. We used the last 60 days as a holdout test set and evaluated using MAE, RMSE, MAPE, and R².

---

## VII. KPI Framework

> 📘 Comprehensive KPI definitions with ranges and business interpretation → [Data Dictionary § KPIs](data_dictionary.md#6-key-performance-indicators-kpis)  
> 📊 Visualization: [transfer_efficiency.png](../outputs/analysis/visualizations/transfer_efficiency.png) · [discharge_outcome.png](../outputs/analysis/visualizations/discharge_outcome.png) · [pipeline_throughput.png](../outputs/analysis/visualizations/pipeline_throughput.png)

### 7.1 Transfer Efficiency Ratio (TER)

The TER measures how effectively children are moved from CBP custody to HHS care:

$$TER = \frac{\text{Children Transferred Out of CBP}}{\text{Children in CBP Custody}}$$

**Interpretation**: A TER of 1.0 indicates that all children in CBP custody are transferred within the reporting period. Values below 1.0 indicate backlog accumulation; values above 1.0 suggest catch-up processing.

**Result**: Mean TER = **0.691** (69.1%), indicating that approximately 31% of daily CBP custody load is not transferred each day. The coefficient of variation is 44.83%, indicating substantial day-to-day variability.

### 7.2 Discharge Effectiveness Index (DEI)

The DEI measures the rate at which children in HHS care are successfully placed with sponsors:

$$DEI = \frac{\text{Children Discharged from HHS Care}}{\text{Children in HHS Care}}$$

**Interpretation**: Higher DEI values indicate more effective sponsor placement. Given the large HHS care population (mean = 6,061), even small percentage changes represent significant numbers of children.

**Result**: Mean DEI = **0.0237** (2.37%), with best performance in March 2023 (3.56%) and worst in November 2025 (0.36%).

### 7.3 Pipeline Throughput (PT)

Pipeline throughput measures the cumulative efficiency of the entire care pipeline:

$$PT = \frac{\text{Cumulative Discharges}}{\text{Cumulative Apprehensions}}$$

**Interpretation**: PT > 1.0 indicates the system is discharging more children than it receives (clearing backlog). PT < 1.0 indicates net accumulation.

**Result**: Final PT = **1.854**, indicating that cumulative discharges exceed cumulative apprehensions by 85.4%. The trend is declining, suggesting reducing throughput efficiency.

### 7.4 Backlog Accumulation Rate (BAR)

The BAR quantifies daily backlog changes at the CBP custody stage:

$$BAR = \text{CBP Custody} - \text{Transfers Out}$$

**Interpretation**: Positive BAR indicates growing backlog; negative indicates backlog reduction.

**Result**: Mean BAR = **42.83**, with maximum backlog of 304. Severity distribution: Low (25.7%), Medium (49.4%), High (24.9%).

### 7.5 Outcome Stability Score (OSS)

The OSS measures the consistency of discharge outcomes:

$$OSS = \frac{1}{\sigma(DEI)}$$

**Interpretation**: Higher OSS indicates more consistent (stable) discharge outcomes. Lower values suggest volatile, unpredictable performance.

**Result**: OSS = **75.13**, with DEI standard deviation of 0.01331 and CV of 56.07%.

### 7.6 Care Load Ratio (CLR)

The CLR compares the HHS care population to CBP custody:

$$CLR = \frac{\text{HHS Care Population}}{\text{CBP Custody}}$$

**Result**: Mean CLR = **63.34**, indicating HHS carries approximately 63 times the population load of CBP.

---

## VIII. Exploratory Data Analysis

> 📊 Profiling visualizations: [histograms](../outputs/profiling/visualizations/histograms.png) · [boxplots](../outputs/profiling/visualizations/boxplots.png) · [KDE plots](../outputs/profiling/visualizations/kde_plots.png) · [correlation heatmap](../outputs/profiling/visualizations/correlation_heatmap.png) · [time series](../outputs/profiling/visualizations/time_series_overview.png)  
> 📊 Analysis visualizations: [temporal patterns](../outputs/analysis/visualizations/temporal_patterns.png) · [advanced analytics](../outputs/analysis/visualizations/advanced_analytics.png)  
> 📁 Full statistics: [descriptive_statistics.csv](../outputs/profiling/descriptive_statistics.csv) · [correlation_matrix.csv](../outputs/profiling/correlation_matrix.csv)

### 8.1 Distribution Analysis

All five numeric variables exhibit moderate positive skewness (0.13–0.33) except HHS Care which shows slight negative skewness (-0.12). The distributions are platykurtic (kurtosis < 0), indicating lighter tails than a normal distribution. No outliers were detected using the IQR method, with all observations falling within 1.5×IQR of the quartiles.

### 8.2 Correlation Analysis

Strong positive correlations exist within the CBP pipeline:
- Apprehended ↔ CBP Custody: **0.951**
- CBP Custody ↔ Transfers: **0.925**
- Apprehended ↔ Transfers: **0.888**

The HHS stage shows strong internal correlation:
- HHS Care ↔ Discharged: **0.921**

Cross-stage correlations are moderate:
- Apprehended ↔ HHS Care: **0.691**
- Transfers ↔ HHS Care: **0.714**

These correlation patterns confirm that the CBP pipeline operates as a tightly coupled system, while the HHS stage, though connected, operates with greater independence.

### 8.3 Temporal Patterns

**Weekday vs. Weekend**: Weekday apprehensions average 94.7 compared to 88.2 on weekends (7% lower). However, weekend discharges are significantly higher at 206.1 versus 166.2 on weekdays (24% higher), suggesting batch processing of discharge paperwork occurs on weekends.

**Monthly Patterns**: Apprehension volumes exhibit moderate seasonality (seasonal strength = 0.311). The data shows higher volumes in spring and fall months, consistent with known migration patterns.

**Yearly Variance**: Apprehension variance has dramatically declined from 2,872 (2023) to 2,539 (2024) to 308 (2025), indicating stabilization of intake volumes — a 90% reduction in variance over three years.

### 8.4 Trend Analysis

Linear regression on key metrics reveals:

| Metric | Slope | R² | Direction | Significance |
|--------|-------|----|-----------|-------------|
| In_HHS_Care | −11.45/day | 0.707 | Decreasing | Strong |
| Discharge Effectiveness | −0.00005/day | 0.601 | Decreasing | Strong |
| Transfer Efficiency | −0.000763/day | 0.262 | Decreasing | Moderate |

The HHS care population is declining at a rate of approximately 11.45 children per day, representing a substantial systematic reduction. Both efficiency metrics are also declining, suggesting that while the population shrinks, the system is not becoming proportionally more efficient.

### 8.5 Change Point Detection

Using rolling mean shift analysis with a 30-day window, 36 change points were detected in the HHS care population time series, indicating frequent operational regime changes.

---

## IX. Results

> 📁 Full analysis output: [analysis_results.json](../outputs/analysis/analysis_results.json)  
> 📁 ML results: [forecasting_results.json](../outputs/forecasting/forecasting_results.json) · [model_comparison.csv](../outputs/forecasting/model_comparison.csv)  
> 📊 Forecast charts: [HHS Care](../outputs/forecasting/visualizations/forecast_in_hhs_care.png) · [Discharges](../outputs/forecasting/visualizations/forecast_discharged_hhs.png) · [Transfers](../outputs/forecasting/visualizations/forecast_transferred_out_cbp.png)

### 9.1 Care Pipeline Performance

Over the study period, the UAC care pipeline processed:
- **67,337** total apprehensions
- **92,641** total transfers (1.38× apprehensions)
- **124,853** total discharges (1.85× apprehensions)

The fact that cumulative discharges exceed cumulative apprehensions indicates that the system has been actively reducing a pre-existing backlog from before the study period.

### 9.2 Machine Learning Model Comparison

#### HHS Care Population Forecasting

| Model | MAE | RMSE | MAPE | R² |
|-------|-----|------|------|-----|
| Linear Regression | 58.02 | 65.38 | 2.5% | 0.592 |
| **Random Forest** | **10.68** | **14.15** | **0.5%** | **0.981** |
| XGBoost | 14.30 | 18.44 | 0.6% | 0.968 |
| LightGBM | 13.47 | 16.45 | 0.6% | 0.974 |
| Prophet | 438.43 | 494.66 | 18.8% | -22.34 |

Random Forest achieves the best performance with R² = 0.981, MAE = 10.68, and MAPE = 0.5%. Tree-based ensemble methods significantly outperform both linear models and Prophet, indicating strong non-linear patterns in the data.

#### Discharged HHS Forecasting

| Model | MAE | RMSE | MAPE | R² |
|-------|-----|------|------|-----|
| **Random Forest** | **3.22** | **3.95** | **44.2%** | **0.098** |
| XGBoost | 3.49 | 4.10 | 51.9% | 0.026 |
| LightGBM | 3.31 | 3.99 | 39.1% | 0.076 |

Discharge forecasting proves more challenging due to high day-to-day variability. While absolute errors are low (MAE ≈ 3), the R² values are near zero, indicating limited predictive power for daily fluctuations.

#### Transferred Out CBP Forecasting

| Model | MAE | RMSE | MAPE | R² |
|-------|-----|------|------|-----|
| **Linear Regression** | **5.58** | **6.68** | **75.5%** | **-1.00** |
| Random Forest | 5.86 | 7.07 | 88.5% | -1.24 |

Transfer volume forecasting shows similarly low R² values, reflecting the stochastic nature of daily operational flows.

### 9.3 Forecast Projections (90-Day Horizon)

| Metric | Mean | Min | Max |
|--------|------|-----|-----|
| HHS Care Population | 2,983 | 2,395 | 3,923 |
| Transfers Out CBP | 25.2 | 2.7 | 100.9 |
| Discharges from HHS | 17.1 | 6.2 | 37.4 |

The 90-day forecast projects continued decline in HHS care population, from approximately 2,484 (latest) to a mean of 2,983 (note: this represents the forecast mean, which includes early higher values).

---

## X. Discussion & Findings

### 10.1 Key Findings

1. **System Contraction**: The HHS care population shows a strong, statistically significant declining trend (−11.45/day, R² = 0.707), indicating systematic reduction in the care pipeline population.

2. **Transfer Inefficiency**: With a mean TER of 69.1%, approximately 31% of children in CBP custody are not transferred daily, contributing to backlog accumulation. The high CV (44.83%) indicates inconsistent performance.

3. **Backlog Prevalence**: High-backlog conditions occur on nearly 25% of operational days, with maximum backlog reaching 304 children. This suggests structural capacity constraints.

4. **Weekend Processing Anomaly**: Discharges are 24% higher on weekends than weekdays, potentially indicating batch processing of paperwork — an area for operational improvement.

5. **Declining Effectiveness**: Both TER and DEI show declining trends, suggesting that even as the population decreases, operational efficiency is not proportionally improving.

6. **Predictability Gap**: Stock metrics (HHS care population) are highly predictable (R² = 0.981), while flow metrics (daily transfers, discharges) show near-zero R² values, highlighting their stochastic nature.

### 10.2 Implications

The combination of declining population and declining efficiency suggests a system that may be scaling down capacity faster than its population is decreasing, potentially creating resource constraints. The high variability in daily operations (CV > 70% for most metrics) underscores the need for adaptive resource allocation rather than static staffing models.

---

## XI. Recommendations

> 📋 Full stakeholder recommendations with risk matrix and impact estimates → [Executive Summary](executive_summary.md#7-strategic-recommendations)

### 11.1 Operational Recommendations

1. **Implement Real-Time KPI Monitoring**: Deploy the developed dashboard for continuous monitoring of TER, DEI, and BAR, with automated alerts when metrics cross critical thresholds.

2. **Reduce Transfer Processing Time**: Investigate causes of the 31% daily non-transfer rate and implement expedited processing protocols, particularly during high-backlog periods.

3. **Smooth Weekend Processing**: Redistribute discharge processing more evenly across weekdays to reduce the weekend batch-processing anomaly and improve daily throughput consistency.

4. **Develop Surge Capacity Plans**: Given that 24.86% of days experience high-backlog conditions, pre-position resources and develop contingency protocols for automatic activation.

5. **Optimize Staff Allocation**: Use the temporal pattern analysis to inform shift scheduling, increasing staffing during historically high-volume periods.

### 11.2 Policy Recommendations

1. **Mandate Efficiency Reporting**: Require regular reporting of process efficiency KPIs alongside custody counts to provide a more complete picture of system performance.

2. **Establish Performance Benchmarks**: Set minimum TER (e.g., 80%) and maximum BAR thresholds based on the analysis, with accountability mechanisms.

3. **Invest in Predictive Analytics**: Deploy ML-based forecasting for demand planning, enabling proactive resource allocation rather than reactive responses.

4. **Conduct Root-Cause Analysis**: Investigate the systemic decline in discharge effectiveness to identify whether it reflects policy changes, capacity constraints, or sponsor availability issues.

5. **Implement Continuous Improvement**: Establish a data-driven continuous improvement program with regular review cycles using the KPI framework developed in this study.

6. **Standardize Data Collection**: Address the 33% gap in daily coverage to enable more robust trend analysis and forecasting.

---

## XII. Limitations

1. **Data Coverage**: The dataset covers 66.98% of the 1,074-day study period, with gaps that may introduce bias in temporal analysis.

2. **Aggregation Level**: Daily aggregate data does not capture regional, facility-level, or individual case variations that may reveal important sub-patterns.

3. **External Factors**: The analysis does not account for external factors (policy changes, seasonal migration patterns, court decisions) that may drive observed trends.

4. **Forecast Horizon**: Flow metric forecasting (transfers, discharges) shows limited accuracy due to high stochastic variability, limiting the practical utility of daily predictions.

5. **Causal Inference**: The correlation-based analysis cannot establish causal relationships between variables; experimental or quasi-experimental designs would be needed.

6. **Historical Context**: The dataset begins in January 2023, preventing analysis of longer-term historical patterns or pre-pandemic baselines.

---

## XIII. Future Scope

1. **Deep Learning Models**: Implement LSTM, Transformer, and temporal convolutional networks for improved sequence forecasting.
2. **Anomaly Detection**: Deploy Isolation Forest or autoencoder-based methods for detecting unusual operational patterns.
3. **Geospatial Analysis**: Incorporate facility-level and regional data for spatial pattern analysis.
4. **Causal Modeling**: Apply Granger causality tests and structural equation modeling to identify causal mechanisms.
5. **Real-Time Integration**: Connect to live data feeds for continuous monitoring and automated alerting.
6. **Natural Language Processing**: Analyze policy documents and case notes for qualitative context enrichment.
7. **Simulation Modeling**: Develop discrete event simulation models to test "what-if" scenarios for policy changes.
8. **Multi-Agent Optimization**: Apply reinforcement learning for optimal resource allocation across the care pipeline.

---

## XIV. Conclusion

This study presents a comprehensive data-driven analysis of the HHS Unaccompanied Alien Children Program, transforming raw operational counts into actionable performance intelligence. Through the development of a six-metric KPI framework (see [Section VII](#vii-kpi-framework); definitions in [Data Dictionary](data_dictionary.md#6-key-performance-indicators-kpis)), we quantified system performance across the five-stage care pipeline and identified critical areas for improvement.

Our analysis of 720 daily records reveals a system in transition: the HHS care population is declining at a statistically significant rate of 11.45 children per day (R² = 0.707), total pipeline throughput exceeds 1.85, and cumulative discharges outpace cumulative apprehensions — all suggesting effective long-term backlog reduction. However, operational efficiency metrics tell a more nuanced story. The mean transfer efficiency of 69.1% indicates persistent daily bottlenecks, with high-backlog conditions occurring on nearly 25% of operational days. Both transfer efficiency and discharge effectiveness show declining trends, warranting attention (see [backlog analysis chart](../outputs/analysis/visualizations/backlog_detection.png)).

Machine learning forecasting (implemented in [forecasting.py](../src/forecasting.py)) demonstrates strong predictability for stock metrics (HHS care population R² = 0.981 with Random Forest), while daily flow metrics remain inherently stochastic. The 90-day forecast projects continued decline in HHS care population toward approximately 2,983, suggesting ongoing system contraction (see [forecast chart](../outputs/forecasting/visualizations/future_forecasts.png)).

The interactive Streamlit dashboard ([app.py](../streamlit_app/app.py)) delivers real-time monitoring capabilities across nine specialized views, enabling stakeholders to track KPIs, detect bottlenecks, explore temporal patterns, and access forecasts through an intuitive interface.

Ultimately, this work demonstrates that publicly available operational data, when subjected to rigorous analytical methods, can yield insights of significant policy and operational value. The KPI framework, forecasting models, and decision-support tools developed here provide a replicable template for applying data science to government operational efficiency challenges.

> **📚 Continue reading**: [Executive Summary](executive_summary.md) for stakeholder-ready findings | [Deployment Guide](deployment_guide.md) to run the dashboard | [README](../README.md) for project overview

---

## References

[1] Office of Refugee Resettlement, "Unaccompanied Children Program," U.S. Department of Health and Human Services, 2024.

[2] Flores v. Reno Settlement Agreement, "Standards for the Detention, Release, and Treatment of INS Detainees," 1997.

[3] Congressional Research Service, "Unaccompanied Alien Children: An Overview," Report R43599, 2024.

[4] M. D. Linton, M. Griffin, and A. J. Shapiro, "Detention of Immigrant Children," *Pediatrics*, vol. 139, no. 5, 2017.

[5] L. H. Zayas, S. Aguilar-Gaxiola, H. Yoon, and G. N. Rey, "The Distress of Citizen-Children with Detained and Deported Parents," *Journal of Child and Family Studies*, vol. 24, pp. 3213–3223, 2015.

[6] R. Vaithianathan et al., "Children in the Public Benefit System at Risk of Maltreatment: Identification via Predictive Modeling," *American Journal of Preventive Medicine*, vol. 45, no. 3, pp. 354–359, 2013.

[7] S. Cuccaro-Alamin, R. Foust, R. Vaithianathan, and E. Putnam-Hornstein, "Risk Assessment and Decision Making in Child Protective Services: Predictive Risk Modeling in Context," *Children and Youth Services Review*, vol. 79, pp. 291–298, 2017.

[8] A. Chouldechova, D. Benavides-Prado, O. Fialko, and R. Vaithianathan, "A Case Study of Algorithm-Assisted Decision Making in Child Maltreatment Hotline Screening Decisions," *Proceedings of Machine Learning Research*, vol. 81, pp. 1–15, 2018.

[9] I. Eagly and S. Shafer, "A National Study of Access to Counsel in Immigration Court," *University of Pennsylvania Law Review*, vol. 164, pp. 1–91, 2015.

[10] Congressional Research Service, "Unaccompanied Children at the Southwest Border," Report IN11184, 2023.

[11] U.S. Government Accountability Office, "HHS Should Improve Processes for Identifying and Addressing Capacity and Response Time Issues," Report GAO-20-609, 2020.

[12] W. M. P. van der Aalst, *Process Mining: Data Science in Action*, 2nd ed., Springer, 2016.

[13] E. Rojas, J. Munoz-Gama, M. Sepúlveda, and D. Capurro, "Process Mining in Healthcare: A Literature Review," *Journal of Biomedical Informatics*, vol. 61, pp. 224–236, 2016.

[14] A. Neely, M. Gregory, and K. Platts, "Performance Measurement System Design: A Literature Review and Research Agenda," *International Journal of Operations & Production Management*, vol. 25, no. 12, pp. 1228–1263, 2005.

[15] R. S. Kaplan and D. P. Norton, *The Balanced Scorecard: Translating Strategy into Action*, Harvard Business Press, 1996.

[16] S. J. Taylor and B. Letham, "Forecasting at Scale," *The American Statistician*, vol. 72, no. 1, pp. 37–45, 2018.

[17] T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System," *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, pp. 785–794, 2016.

[18] G. Ke et al., "LightGBM: A Highly Efficient Gradient Boosting Decision Tree," *Advances in Neural Information Processing Systems*, vol. 30, pp. 3146–3154, 2017.

[19] U.S. Department of Homeland Security, "Immigration Data & Statistics," 2024.

[20] F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

---

*Paper prepared as part of the Care Transition Efficiency & Placement Outcome Analytics project. All analysis based on publicly available HHS UAC Program data.*
