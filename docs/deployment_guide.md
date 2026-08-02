# Deployment Guide
## Care Transition Efficiency & Placement Outcome Analytics

---

### 📚 Related Documents

| Document | Description |
|----------|-------------|
| [📖 Research Paper](research_paper.md) | IEEE-style academic analysis (5,000+ words) |
| [📋 Executive Summary](executive_summary.md) | Stakeholder-ready findings & recommendations |
| [📘 Data Dictionary](data_dictionary.md) | All column definitions, KPI formulas, and ranges |
| [📊 Dashboard](../streamlit_app/app.py) | 9-page interactive Streamlit application |
| [📄 README](../README.md) | Project overview & execution flowchart |

---

## 1. Local Development Setup

### 1.1 Prerequisites

- **Python**: 3.10 or higher (tested with 3.12)
- **pip**: Latest version
- **Git**: For version control
- **RAM**: Minimum 4GB recommended
- **Disk**: ~500MB for dependencies

### 1.2 Clone & Install

```bash
# Clone the repository
git clone https://github.com/yourusername/care-transition-analytics.git
cd care-transition-analytics

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 1.3 Run the Analysis Pipeline

The pipeline is orchestrated by [run_pipeline.py](../run_pipeline.py) and invokes three modules:
- [data_profiling.py](../src/data_profiling.py) → Data cleaning & quality assessment
- [analysis.py](../src/analysis.py) → Feature engineering & KPI computation
- [forecasting.py](../src/forecasting.py) → ML model training & forecasting

```bash
# Run all phases (profiling + analysis + forecasting)
python run_pipeline.py

# Run individual phases
python run_pipeline.py --profiling     # Data profiling only
python run_pipeline.py --analysis      # Feature engineering & KPI analysis
python run_pipeline.py --forecast      # ML forecasting only
```

### 1.4 Launch the Streamlit Dashboard

The dashboard ([app.py](../streamlit_app/app.py)) is a self-contained 9-page application with premium glassmorphism design. It reads data from [uac_engineered.csv](../data/engineered/uac_engineered.csv) or computes features inline from the raw CSV.

```bash
streamlit run streamlit_app/app.py
```

The dashboard will be available at `http://localhost:8501`.

---

## 2. Streamlit Cloud Deployment

### 2.1 Prerequisites

- GitHub account
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))

### 2.2 Steps

1. **Push to GitHub**: Ensure your repository is pushed to GitHub with the dataset included.

2. **Connect Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Select your repository
   - Set main file path to: `streamlit_app/app.py`
   - Click "Deploy"

3. **Configuration**: The `.streamlit/config.toml` is already configured with the dark theme.

4. **Environment**: Streamlit Cloud automatically installs dependencies from `streamlit_app/requirements.txt`.

### 2.3 Important Notes

- Ensure the CSV file is included in the repository (not in `.gitignore`)
- Free tier has resource limits; the app should fit within them
- Deploy from the `main` branch for stability

---

## 3. Docker Deployment

### 3.1 Dockerfile

The project includes a pre-configured [Dockerfile](../Dockerfile):

```dockerfile
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "streamlit_app/app.py", \
    "--server.port=8501", \
    "--server.address=0.0.0.0", \
    "--server.headless=true"]
```

### 3.2 Build & Run

```bash
# Build the Docker image
docker build -t care-transition-analytics .

# Run the container
docker run -p 8501:8501 care-transition-analytics

# Run in detached mode
docker run -d -p 8501:8501 --name care-analytics care-transition-analytics

# Stop the container
docker stop care-analytics

# View logs
docker logs care-analytics
```

### 3.3 Docker Compose (Optional)

Create a `docker-compose.yml`:

```yaml
version: '3.8'
services:
  dashboard:
    build: .
    ports:
      - "8501:8501"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Run with:
```bash
docker-compose up -d
```

---

## 4. Project File Structure

```
Care Transition Efficiency & Placement Outcome Analytics/
│
├── HHS_Unaccompanied_Alien_Children_Program.csv   # Source dataset
├── requirements.txt                                # Python dependencies
├── Dockerfile                                      # Docker configuration
├── docker-compose.yml                              # Docker Compose (optional)
├── run_pipeline.py                                 # Pipeline orchestrator
├── README.md                                       # Project documentation
│
├── src/                                            # Analysis modules
│   ├── __init__.py
│   ├── data_profiling.py                          # Phase 0: Data quality
│   ├── analysis.py                                # Steps 3-11: Analytics
│   └── forecasting.py                             # ML forecasting
│
├── streamlit_app/                                  # Dashboard application
│   ├── app.py                                     # Main Streamlit app
│   ├── requirements.txt                           # Dashboard dependencies
│   └── .streamlit/config.toml                     # Theme configuration
│
├── data/                                           # Processed data
│   ├── cleaned/uac_cleaned.csv                    # Cleaned dataset
│   └── engineered/uac_engineered.csv              # Feature-engineered dataset
│
├── outputs/                                        # Analysis outputs
│   ├── profiling/                                 # Data quality reports
│   │   ├── profiling_results.json
│   │   ├── descriptive_statistics.csv
│   │   ├── correlation_matrix.csv
│   │   ├── missing_value_report.csv
│   │   └── visualizations/                        # 6 profiling charts
│   ├── analysis/                                  # KPI analysis
│   │   ├── analysis_results.json
│   │   └── visualizations/                        # 7 analysis charts
│   └── forecasting/                               # ML results
│       ├── forecasting_results.json
│       ├── model_comparison.csv
│       └── visualizations/                        # 7 forecast charts
│
└── docs/                                           # Documentation
    ├── research_paper.md                          # IEEE research paper
    ├── executive_summary.md                       # Stakeholder report
    ├── data_dictionary.md                         # Data dictionary
    └── deployment_guide.md                        # This file
```

---

## 5. Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'plotly'` | Run `pip install -r requirements.txt` |
| `FileNotFoundError: uac_cleaned.csv` | Run `python run_pipeline.py --profiling` first |
| `FileNotFoundError: uac_engineered.csv` | Run `python run_pipeline.py --analysis` first |
| Streamlit app shows blank page | Check if CSV file is in the correct path |
| Prophet installation fails | Install `cmdstan` first: `pip install cmdstanpy && python -m cmdstanpy.install_cmdstan` |
| Docker build fails on ARM Mac | Add `--platform linux/amd64` to docker build command |
| Port 8501 already in use | Use `--server.port=8502` or stop the existing process |

### Performance Notes

- First Streamlit load may take 10-20 seconds as it processes the dataset
- The forecasting page may take additional time to compute predictions
- For large-scale deployment, consider caching data with `@st.cache_data`

---

## 6. Environment Variables

No environment variables are required for basic operation. For optional customization:

| Variable | Default | Description |
|----------|---------|-------------|
| `STREAMLIT_SERVER_PORT` | 8501 | Dashboard port |
| `STREAMLIT_SERVER_ADDRESS` | localhost | Bind address |
| `STREAMLIT_THEME_BASE` | dark | Theme (dark/light) |

---

## 7. Updating the Dataset

To update the analysis with new data:

1. Replace `HHS_Unaccompanied_Alien_Children_Program.csv` with the updated file
2. Ensure the same column format is maintained
3. Run `python run_pipeline.py` to regenerate all outputs
4. Restart the Streamlit dashboard

The dashboard will automatically reflect the updated data.
