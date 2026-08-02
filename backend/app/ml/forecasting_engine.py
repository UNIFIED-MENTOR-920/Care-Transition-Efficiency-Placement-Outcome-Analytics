import numpy as np
import pandas as pd
from datetime import timedelta
from typing import Dict, Any, List, Tuple
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
try:
    from xgboost import XGBRegressor
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False


def custom_damped_holt(series: pd.Series, horizon: int, alpha: float = 0.3, beta: float = 0.1, phi: float = 0.9):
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


def prepare_lag_features(df: pd.DataFrame, target_col: str, lag_days: int = 7) -> Tuple[pd.DataFrame, List[str]]:
    fdf = df[['Date', target_col]].copy().dropna(subset=[target_col])
    for lag in range(1, lag_days + 1):
        fdf[f'lag_{lag}'] = fdf[target_col].shift(lag)
    fdf['rolling_mean_7'] = fdf[target_col].shift(1).rolling(7, min_periods=1).mean()
    fdf['rolling_std_7'] = fdf[target_col].shift(1).rolling(7, min_periods=1).std()
    fdf['rolling_mean_30'] = fdf[target_col].shift(1).rolling(30, min_periods=1).mean()
    fdf['day_of_week'] = fdf['Date'].dt.dayofweek
    fdf['month'] = fdf['Date'].dt.month
    fdf['day_of_year'] = fdf['Date'].dt.dayofyear
    fdf.dropna(inplace=True)
    feature_cols = [c for c in fdf.columns if c not in ['Date', target_col]]
    return fdf, feature_cols


def run_forecast_models(df: pd.DataFrame, target_col: str, horizon: int = 30) -> Dict[str, Any]:
    """Fit multi-model forecasts: ExpSmoothing/DampedHolt, Linear Trend, Random Forest, XGBoost."""
    if target_col not in df.columns or df.empty:
        return {}

    ts_df = df.set_index('Date')[target_col].dropna().asfreq('D').interpolate(method='linear')
    last_date = ts_df.index[-1]
    future_dates = pd.date_range(last_date + timedelta(days=1), periods=horizon)
    future_dates_str = [d.strftime('%Y-%m-%d') for d in future_dates]

    # 1. Damped Holt / Exponential Smoothing
    try:
        if HAS_STATSMODELS:
            model_es = ExponentialSmoothing(ts_df, trend='add', seasonal=None, damped_trend=True).fit(optimized=True)
            forecast_es = model_es.forecast(horizon)
            resids = model_es.resid.dropna()
        else:
            forecast_es, resids = custom_damped_holt(ts_df, horizon)
        std_resid = float(resids.std()) if len(resids) > 0 else 0.0
        es_vals = np.maximum(0, forecast_es.values).round(2).tolist()
        es_upper = np.maximum(0, forecast_es.values + 1.96 * std_resid).round(2).tolist()
        es_lower = np.maximum(0, forecast_es.values - 1.96 * std_resid).round(2).tolist()
    except Exception:
        es_vals = [float(ts_df.tail(7).mean())] * horizon
        es_upper = es_vals
        es_lower = es_vals

    # 2. Linear Regression Trend
    y_vals = ts_df.values
    X_idx = np.arange(len(ts_df)).reshape(-1, 1)
    lr = LinearRegression().fit(X_idx, y_vals)
    X_fut = np.arange(len(ts_df), len(ts_df) + horizon).reshape(-1, 1)
    lr_vals = np.maximum(0, lr.predict(X_fut)).round(2).tolist()
    r2_lr = round(float(lr.score(X_idx, y_vals)), 4)

    # 3. ML Feature-Based Regression (Random Forest & XGBoost)
    fdf, fcols = prepare_lag_features(df, target_col)
    rf_vals = []
    xgb_vals = []
    if len(fdf) >= 30:
        X_train = fdf[fcols].values
        y_train = fdf[target_col].values
        
        rf = RandomForestRegressor(n_estimators=100, random_state=42)
        rf.fit(X_train, y_train)
        
        if HAS_XGBOOST:
            xgb = XGBRegressor(n_estimators=100, learning_rate=0.05, random_state=42)
            xgb.fit(X_train, y_train)
        else:
            xgb = None

        # Autoregressive multi-step prediction
        last_row = fdf.iloc[-1].copy()
        cur_history = list(ts_df.values)
        
        for i in range(horizon):
            cur_date = future_dates[i]
            # Construct feature vector
            feat_dict = {}
            for lag in range(1, 8):
                feat_dict[f'lag_{lag}'] = cur_history[-lag] if len(cur_history) >= lag else cur_history[-1]
            feat_dict['rolling_mean_7'] = np.mean(cur_history[-7:])
            feat_dict['rolling_std_7'] = np.std(cur_history[-7:]) if len(cur_history) >= 7 else 0.0
            feat_dict['rolling_mean_30'] = np.mean(cur_history[-30:]) if len(cur_history) >= 30 else np.mean(cur_history)
            feat_dict['day_of_week'] = cur_date.dayofweek
            feat_dict['month'] = cur_date.month
            feat_dict['day_of_year'] = cur_date.dayofyear
            
            x_vec = np.array([[feat_dict[c] for c in fcols]])
            pred_rf = float(max(0, rf.predict(x_vec)[0]))
            rf_vals.append(round(pred_rf, 2))
            
            if xgb is not None:
                pred_xgb = float(max(0, xgb.predict(x_vec)[0]))
                xgb_vals.append(round(pred_xgb, 2))
            else:
                xgb_vals.append(round(pred_rf, 2))
            
            cur_history.append(pred_rf)

    else:
        rf_vals = lr_vals
        xgb_vals = lr_vals

    return {
        "target": target_col,
        "horizon_days": horizon,
        "dates": future_dates_str,
        "damped_holt": {
            "values": es_vals,
            "upper_95": es_upper,
            "lower_95": es_lower
        },
        "linear_trend": {
            "values": lr_vals,
            "r2_score": r2_lr
        },
        "random_forest": {
            "values": rf_vals
        },
        "xgboost": {
            "values": xgb_vals
        },
        "ensemble_mean": np.mean([es_vals, lr_vals, rf_vals, xgb_vals], axis=0).round(2).tolist()
    }
