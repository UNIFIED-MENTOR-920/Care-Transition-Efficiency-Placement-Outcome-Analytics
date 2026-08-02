import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["data_loaded"] is True
    assert data["total_records"] > 0


def test_analytics_summary():
    response = client.get("/api/v1/analytics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "latest_metrics" in data
    assert "totals" in data
    assert data["totals"]["total_apprehensions"] > 0


def test_analytics_series():
    response = client.get("/api/v1/analytics/series")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] > 0
    assert len(data["series"]) > 0


def test_forecasting_predict():
    response = client.get("/api/v1/forecasting/predict?target=In_HHS_Care&horizon=30")
    assert response.status_code == 200
    data = response.json()
    assert data["horizon_days"] == 30
    assert len(data["dates"]) == 30
    assert len(data["ensemble_mean"]) == 30


def test_optimization_alerts():
    response = client.get("/api/v1/optimization/alerts")
    assert response.status_code == 200
    data = response.json()
    assert "alerts" in data


def test_copilot_briefing():
    response = client.get("/api/v1/copilot/briefing")
    assert response.status_code == 200
    data = response.json()
    assert "summary_text" in data
    assert "recommendations" in data


def test_copilot_query():
    response = client.post("/api/v1/copilot/query", json={"query": "What is the 30 day forecast for HHS care?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert data["category"] == "Forecasting"
