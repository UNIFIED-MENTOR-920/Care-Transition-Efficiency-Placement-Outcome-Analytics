# CareFlow AI: Enterprise Care Transition & Placement Intelligence Platform

> **Modern Enterprise SaaS Platform Modernization**  
> *Transformed from legacy Streamlit script into a high-performance React 19 + FastAPI + Firebase architecture.*

---

## 🏛️ System Architecture

```mermaid
graph TD
    User([Enterprise Analyst / Executive]) -->|HTTPS / WSS| Frontend[React 19 Vite SPA]
    
    subgraph Frontend Architecture
        Frontend --> AuthContext[Firebase Authentication]
        Frontend --> ZustandStore[Zustand App Store]
        Frontend --> ReactQuery[TanStack React Query]
        Frontend --> UIComponents[Glassmorphism UI System]
    end

    subgraph Firebase Cloud Services
        AuthContext -->|OAuth / JWT| FirebaseAuth[Firebase Auth Services]
        Frontend -->|Static Content| FirebaseHosting[Firebase Hosting CDN]
        Frontend -->|User Preferences| Firestore[Firestore NoSQL Database]
    end

    subgraph FastAPI Microservices Backend
        ReactQuery -->|REST API Requests| FastAPI[Python FastAPI Service]
        FastAPI --> Pipeline[Data Engineering & Feature Engine]
        FastAPI --> ForecastEngine[Multi-Model ML & Time-Series Engine]
        FastAPI --> OptimEngine[Care Flow & Capacity Optimizer]
        FastAPI --> CopilotEngine[CareFlow AI Copilot]
    end

    subgraph Machine Learning Suite
        ForecastEngine --> ExpSmoothing[Damped Holt / Exp Smoothing]
        ForecastEngine --> Random...[Random Forest Regressor]
        ForecastEngine --> XGBoostEngine[XGBoost Regressor]
        ForecastEngine --> LinearTrend[Linear Regression Trend]
    end
```

---

## 🚀 Key Enterprise Features

- **Zero Streamlit Dependency**: 100% purged of Streamlit dependencies (`streamlit`, `st.sidebar`, `st.plotly_chart`, `st.session_state`).
- **React 19 SPA Architecture**: Vite + TypeScript + Tailwind CSS + Framer Motion + Plotly React.
- **Glassmorphism UI Aesthetics**: Dark/Light mode, glowing metric cards, responsive navigation, date range controls, and dynamic alert sliders.
- **FastAPI Microservices**: Asynchronous Python backend serving analytical data, feature pipelines, capacity optimization, and machine learning inferences.
- **Multi-Model AI Forecasting Simulator**: Compare Damped Holt, Linear Trend, Random Forest, and XGBoost forecasts across 30, 60, 90, 180, and 365-day horizons with 95% confidence bands.
- **CareFlow AI Copilot**: Interactive decision intelligence assistant providing natural language briefings, risk evaluations, and optimization strategies.
- **Firebase Auth & Cloud Native Deployment**: Ready for Firebase Hosting, Google Cloud Run containerization, and automated GitHub Actions CI/CD workflows.

---

## 📊 Analytics Modules

| Dashboard Page | Purpose | Key Metrics / Visualizations |
| :--- | :--- | :--- |
| **🏠 Executive Command Center** | Macro system status | CBP Custody, HHS Care Load, Daily Discharges, Program Throughput |
| **📊 KPI Analytics** | Operational efficiency ratios | Transfer Efficiency Ratio (TER), Discharge DEI, Care Load Ratio |
| **🔄 Care Pipeline** | Stage dynamics | 5-Stage child flow stepper, active population stacked area chart |
| **⚡ Transfer Efficiency** | Lag & bottleneck velocity | CBP-to-HHS transfer rates, daily backlog accumulation |
| **📈 Outcome Analytics** | Placement outcome stability | 7-day rolling discharge velocity, placement stability index |
| **🚨 Bottleneck Alerts** | Real-time threshold monitoring | TER floor alerts, capacity utilization alerts, What-If surge simulator |
| **📅 Trend Analysis** | Time-series decomposition | STL decomposition, rolling moving averages (MA7 / MA30) |
| **🔮 AI Forecasting** | Multi-horizon prediction | ExpSmoothing, Random Forest, XGBoost, 30-365 day prediction bands |
| **📋 Executive Insights** | Decision briefings | Automated Executive Briefings, PDF & CSV report export |

---

## 🛠️ Tech Stack Breakdown

- **Frontend**: React 19, Vite, TypeScript, Tailwind CSS, Framer Motion, Plotly React, Recharts, Zustand, TanStack React Query, Lucide Icons, jsPDF, html2canvas.
- **Backend API**: FastAPI, Python 3.11+, Pandas, NumPy, Scikit-Learn, XGBoost, Statsmodels, Uvicorn, Pytest.
- **Database & Hosting**: Firebase Authentication, Firestore, Firebase Storage, Firebase Hosting.
- **DevOps**: Docker, Docker Compose, Google Cloud Run, GitHub Actions CI/CD.

---

## 💻 Local Development Setup

### 1. Backend API (FastAPI)
```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Run FastAPI backend server (Port 8000)
uvicorn app.main:app --reload --port 8000
```
API Documentation: `http://localhost:8000/api/v1/docs`

### 2. Frontend SPA (React Vite)
```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start Vite development server (Port 5173)
npm run dev
```
Frontend App: `http://localhost:5173`

---

## 🧪 Testing & Verification

```bash
# Run FastAPI unit tests
$env:PYTHONPATH="backend"; python -m pytest backend/tests

# Verify React build & TypeScript compilation
cd frontend && npm run build
```

---

## 🐳 Docker & Cloud Deployment

### Build & Run with Docker Compose
```bash
docker-compose up --build
```

### Deploy to Firebase Hosting
```bash
firebase deploy --only hosting
```

---

## 📜 License
Enterprise SaaS Proprietary — CareFlow AI Architecture
