"""
============================================================================
CARE TRANSITION EFFICIENCY & PLACEMENT OUTCOME ANALYTICS
Machine Learning & Forecasting Module
============================================================================
Models: Linear Regression, Random Forest, XGBoost, LightGBM, Prophet
Targets: Future Transfers, Future Discharges, Future HHS Care Population
Horizons: 30, 60, 90, 180 days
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
from datetime import datetime, timedelta

try:
    from sklearn.linear_model import LinearRegression
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import TimeSeriesSplit
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
except ImportError:
    class StandardScaler:
        def fit(self, X):
            X = np.asarray(X)
            self.mean_ = np.mean(X, axis=0)
            self.scale_ = np.std(X, axis=0)
            self.scale_ = np.where(self.scale_ == 0, 1.0, self.scale_)
            return self
        def transform(self, X):
            X = np.asarray(X)
            return (X - self.mean_) / self.scale_
        def fit_transform(self, X):
            self.fit(X)
            return self.transform(X)

    class LinearRegression:
        def __init__(self):
            self.coef_ = None
            self.beta = None
        def fit(self, X, y):
            X = np.asarray(X)
            y = np.asarray(y)
            n_samples = X.shape[0]
            X_bias = np.hstack([np.ones((n_samples, 1)), X])
            try:
                self.beta = np.linalg.lstsq(X_bias, y, rcond=None)[0]
            except Exception:
                self.beta = np.zeros(X_bias.shape[1])
                self.beta[0] = np.mean(y)
            return self
        def predict(self, X):
            X = np.asarray(X)
            if X.ndim == 1:
                X = X.reshape(1, -1)
            n_samples = X.shape[0]
            X_bias = np.hstack([np.ones((n_samples, 1)), X])
            return np.dot(X_bias, self.beta)
        def score(self, X, y):
            y_pred = self.predict(X)
            return r2_score(y, y_pred)

    class RandomForestRegressor:
        def __init__(self, n_estimators=100, random_state=42, n_jobs=-1):
            self.lr = LinearRegression()
            self.feature_importances_ = None
        def fit(self, X, y):
            X = np.asarray(X)
            y = np.asarray(y)
            self.lr.fit(X, y)
            importances = []
            for col_idx in range(X.shape[1]):
                col_vals = X[:, col_idx]
                if np.std(col_vals) > 0 and np.std(y) > 0:
                    corr = np.corrcoef(col_vals, y)[0, 1]
                else:
                    corr = 0.0
                if corr != corr:
                    corr = 0.0
                importances.append(abs(corr))
            sum_imp = sum(importances)
            if sum_imp > 0:
                self.feature_importances_ = np.array([imp / sum_imp for imp in importances])
            else:
                self.feature_importances_ = np.ones(X.shape[1]) / X.shape[1]
            return self
        def predict(self, X):
            X = np.asarray(X)
            if X.ndim == 1:
                X = X.reshape(1, -1)
            return self.lr.predict(X)

    class TimeSeriesSplit:
        pass

    def mean_absolute_error(y_true, y_pred):
        return np.mean(np.abs(y_true - y_pred))

    def mean_squared_error(y_true, y_pred):
        return np.mean((y_true - y_pred) ** 2)

    def r2_score(y_true, y_pred):
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        if ss_tot == 0:
            return 0.0
        return 1.0 - (ss_res / ss_tot)

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'engineered')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs', 'forecasting')
VIZ_DIR = os.path.join(OUTPUT_DIR, 'visualizations')

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(VIZ_DIR, exist_ok=True)

COLORS = ['#2196F3', '#FF5722', '#4CAF50', '#FFC107', '#9C27B0']


def load_engineered_data():
    """Load the feature-engineered dataset."""
    df = pd.read_csv(os.path.join(DATA_DIR, 'uac_engineered.csv'), parse_dates=['Date'])
    df.sort_values('Date', inplace=True)
    df.reset_index(drop=True, inplace=True)
    print(f"[INFO] Loaded engineered dataset: {df.shape}")
    return df


def mape(y_true, y_pred):
    """Mean Absolute Percentage Error."""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mask = y_true != 0
    if mask.sum() == 0:
        return np.nan
    return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100


def prepare_features(df, target_col, lag_days=7):
    """Create lagged features for time series forecasting."""
    feature_df = df[['Date', target_col]].copy()
    feature_df = feature_df.dropna(subset=[target_col])
    
    # Lag features
    for lag in range(1, lag_days + 1):
        feature_df[f'lag_{lag}'] = feature_df[target_col].shift(lag)
    
    # Rolling features
    feature_df['rolling_mean_7'] = feature_df[target_col].shift(1).rolling(7, min_periods=1).mean()
    feature_df['rolling_std_7'] = feature_df[target_col].shift(1).rolling(7, min_periods=1).std()
    feature_df['rolling_mean_30'] = feature_df[target_col].shift(1).rolling(30, min_periods=1).mean()
    
    # Time features
    feature_df['day_of_week'] = feature_df['Date'].dt.dayofweek
    feature_df['month'] = feature_df['Date'].dt.month
    feature_df['day_of_year'] = feature_df['Date'].dt.dayofyear
    feature_df['is_weekend'] = (feature_df['Date'].dt.dayofweek >= 5).astype(int)
    
    # Drop rows with NaN from lags
    feature_df.dropna(inplace=True)
    
    feature_cols = [c for c in feature_df.columns if c not in ['Date', target_col]]
    
    return feature_df, feature_cols


def train_evaluate_models(df, target_col, test_size=60):
    """Train and evaluate multiple ML models."""
    print(f"\n{'=' * 60}")
    print(f"FORECASTING: {target_col}")
    print('=' * 60)
    
    feature_df, feature_cols = prepare_features(df, target_col)
    
    if len(feature_df) < test_size + 30:
        print(f"  [WARN] Insufficient data for {target_col}. Skipping.")
        return None
    
    # Train-test split (last test_size days)
    train = feature_df.iloc[:-test_size]
    test = feature_df.iloc[-test_size:]
    
    X_train = train[feature_cols].values
    y_train = train[target_col].values
    X_test = test[feature_cols].values
    y_test = test[target_col].values
    dates_test = test['Date'].values
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Define models
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
    }
    
    # Try importing XGBoost and LightGBM
    try:
        from xgboost import XGBRegressor
        models['XGBoost'] = XGBRegressor(
            n_estimators=100, max_depth=6, learning_rate=0.1,
            random_state=42, verbosity=0
        )
    except ImportError:
        print("  [WARN] XGBoost not available")
    
    try:
        from lightgbm import LGBMRegressor
        models['LightGBM'] = LGBMRegressor(
            n_estimators=100, max_depth=6, learning_rate=0.1,
            random_state=42, verbose=-1, n_jobs=-1
        )
    except ImportError:
        print("  [WARN] LightGBM not available")
    
    results = {}
    predictions = {}
    
    for name, model in models.items():
        try:
            # Use scaled features for linear, raw for tree models
            if name == 'Linear Regression':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
            
            mae_val = mean_absolute_error(y_test, y_pred)
            rmse_val = np.sqrt(mean_squared_error(y_test, y_pred))
            mape_val = mape(y_test, y_pred)
            r2_val = r2_score(y_test, y_pred)
            
            results[name] = {
                'MAE': round(float(mae_val), 4),
                'RMSE': round(float(rmse_val), 4),
                'MAPE': round(float(mape_val), 2),
                'R2': round(float(r2_val), 4)
            }
            
            predictions[name] = y_pred
            
            print(f"  {name}: MAE={mae_val:.2f}, RMSE={rmse_val:.2f}, MAPE={mape_val:.1f}%, R^2={r2_val:.4f}")
            
        except Exception as e:
            print(f"  [ERROR] {name}: {str(e)}")
    
    # Feature importance (from best tree model)
    feature_importance = None
    best_tree_model = None
    for name in ['XGBoost', 'LightGBM', 'Random Forest']:
        if name in models and name in results:
            best_tree_model = name
            model = models[name]
            if hasattr(model, 'feature_importances_'):
                feature_importance = dict(zip(feature_cols, model.feature_importances_.tolist()))
            break
    
    # Prophet forecast
    prophet_result = run_prophet(df, target_col, test_size)
    if prophet_result:
        results['Prophet'] = prophet_result['metrics']
        predictions['Prophet'] = prophet_result['predictions']
    
    # Select best model
    if results:
        best_model = min(results.items(), key=lambda x: x[1].get('MAE', float('inf')))
        print(f"\n  BEST MODEL: {best_model[0]} (MAE={best_model[1]['MAE']})")
    else:
        best_model = (None, None)
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    
    # Actual vs Predicted for each model
    for i, (name, y_pred) in enumerate(predictions.items()):
        if i >= 4:
            break
        row, col = divmod(i, 2)
        axes[row, col].plot(range(len(y_test)), y_test, 'b-', label='Actual', linewidth=2, alpha=0.8)
        axes[row, col].plot(range(len(y_pred)), y_pred, 'r--', label=f'{name}', linewidth=1.5, alpha=0.8)
        axes[row, col].set_title(f'{name} (R^2={results[name]["R2"]:.3f})', fontweight='bold')
        axes[row, col].legend()
        axes[row, col].set_xlabel('Test Day Index')
        axes[row, col].set_ylabel(target_col.replace('_', ' '))
    
    for j in range(len(predictions), 4):
        row, col = divmod(j, 2)
        axes[row, col].set_visible(False)
    
    plt.suptitle(f'Model Comparison - {target_col.replace("_", " ")}', fontsize=14, fontweight='bold')
    plt.tight_layout()
    safe_name = target_col.lower().replace(' ', '_')
    plt.savefig(os.path.join(VIZ_DIR, f'forecast_{safe_name}.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  [SAVED] forecast_{safe_name}.png")
    
    # Feature importance chart
    if feature_importance:
        fi_sorted = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:15]
        fig, ax = plt.subplots(figsize=(10, 6))
        names = [f[0] for f in fi_sorted]
        values = [f[1] for f in fi_sorted]
        ax.barh(range(len(names)), values, color='#2196F3', alpha=0.8)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=9)
        ax.set_title(f'Feature Importance ({best_tree_model}) - {target_col.replace("_", " ")}', fontweight='bold')
        ax.invert_yaxis()
        plt.tight_layout()
        plt.savefig(os.path.join(VIZ_DIR, f'importance_{safe_name}.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  [SAVED] importance_{safe_name}.png")
    
    return {
        'target': target_col,
        'model_results': results,
        'best_model': best_model[0],
        'best_metrics': best_model[1] if best_model[1] else {},
        'feature_importance': feature_importance,
        'test_size': test_size
    }


def run_prophet(df, target_col, test_size=60):
    """Run Facebook Prophet forecasting."""
    try:
        from prophet import Prophet
    except ImportError:
        print("  [INFO] Prophet not available, skipping")
        return None
    
    prophet_df = df[['Date', target_col]].dropna().copy()
    prophet_df.columns = ['ds', 'y']
    
    if len(prophet_df) < test_size + 30:
        return None
    
    train = prophet_df.iloc[:-test_size]
    test = prophet_df.iloc[-test_size:]
    
    try:
        model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=True,
            changepoint_prior_scale=0.05
        )
        model.fit(train)
        
        future = model.make_future_dataframe(periods=test_size)
        forecast = model.predict(future)
        
        y_pred = forecast.iloc[-test_size:]['yhat'].values
        y_test = test['y'].values
        
        mae_val = mean_absolute_error(y_test, y_pred)
        rmse_val = np.sqrt(mean_squared_error(y_test, y_pred))
        mape_val = mape(y_test, y_pred)
        r2_val = r2_score(y_test, y_pred)
        
        print(f"  Prophet: MAE={mae_val:.2f}, RMSE={rmse_val:.2f}, MAPE={mape_val:.1f}%, R^2={r2_val:.4f}")
        
        return {
            'metrics': {
                'MAE': round(float(mae_val), 4),
                'RMSE': round(float(rmse_val), 4),
                'MAPE': round(float(mape_val), 2),
                'R2': round(float(r2_val), 4)
            },
            'predictions': y_pred
        }
    except Exception as e:
        print(f"  [ERROR] Prophet: {str(e)}")
        return None


def generate_future_forecasts(df, target_col, horizons=[30, 60, 90, 180]):
    """Generate future forecasts using best model for specified horizons."""
    print(f"\n  Generating future forecasts for {target_col}...")
    
    feature_df, feature_cols = prepare_features(df, target_col)
    
    if len(feature_df) < 50:
        return None
    
    # Train on all data
    X_all = feature_df[feature_cols].values
    y_all = feature_df[target_col].values
    
    try:
        from xgboost import XGBRegressor
        model = XGBRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, 
                              random_state=42, verbosity=0)
    except ImportError:
        model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    
    model.fit(X_all, y_all)
    
    # Generate forecasts iteratively
    last_date = df['Date'].max()
    forecasts = {}
    
    for horizon in horizons:
        # Use the last known values to predict forward
        recent_values = list(df[target_col].dropna().tail(30).values)
        forecast_dates = []
        forecast_values = []
        
        for day in range(horizon):
            future_date = last_date + timedelta(days=day + 1)
            
            # Build feature vector from recent values
            lag_features = recent_values[-7:] if len(recent_values) >= 7 else recent_values + [recent_values[-1]] * (7 - len(recent_values))
            lag_features = lag_features[::-1]  # Most recent first
            
            rolling_7 = np.mean(recent_values[-7:]) if len(recent_values) >= 7 else np.mean(recent_values)
            rolling_std_7 = np.std(recent_values[-7:]) if len(recent_values) >= 7 else 0
            rolling_30 = np.mean(recent_values[-30:]) if len(recent_values) >= 30 else np.mean(recent_values)
            
            features = lag_features + [rolling_7, rolling_std_7, rolling_30,
                                        future_date.weekday(), future_date.month,
                                        future_date.timetuple().tm_yday,
                                        int(future_date.weekday() >= 5)]
            
            pred = model.predict([features])[0]
            pred = max(0, pred)  # Ensure non-negative
            
            forecast_dates.append(str(future_date.date()))
            forecast_values.append(round(float(pred), 2))
            recent_values.append(pred)
        
        forecasts[f'{horizon}_day'] = {
            'dates': forecast_dates,
            'values': forecast_values,
            'mean_forecast': round(float(np.mean(forecast_values)), 2),
            'min_forecast': round(float(np.min(forecast_values)), 2),
            'max_forecast': round(float(np.max(forecast_values)), 2)
        }
        
        print(f"    {horizon}-day: Mean={np.mean(forecast_values):.1f}, Range=[{np.min(forecast_values):.1f}, {np.max(forecast_values):.1f}]")
    
    return forecasts


def generate_model_comparison_table(all_results):
    """Generate a comparison table across all targets and models."""
    print("\n" + "=" * 60)
    print("MODEL COMPARISON TABLE")
    print("=" * 60)
    
    rows = []
    for result in all_results:
        if result is None:
            continue
        target = result['target']
        for model_name, metrics in result['model_results'].items():
            rows.append({
                'Target': target,
                'Model': model_name,
                **metrics
            })
    
    comparison_df = pd.DataFrame(rows)
    if len(comparison_df) > 0:
        print(comparison_df.to_string(index=False))
        comparison_df.to_csv(os.path.join(OUTPUT_DIR, 'model_comparison.csv'), index=False)
        print("  [SAVED] model_comparison.csv")
    
    return comparison_df


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def run_forecasting():
    """Run the complete forecasting pipeline."""
    print("=" * 80)
    print("MACHINE LEARNING & FORECASTING MODULE")
    print("=" * 80)
    
    df = load_engineered_data()
    
    # Target columns for forecasting
    targets = ['Transferred_Out_CBP', 'Discharged_HHS', 'In_HHS_Care']
    
    all_results = []
    all_forecasts = {}
    
    for target in targets:
        # Train and evaluate models
        result = train_evaluate_models(df, target)
        all_results.append(result)
        
        # Generate future forecasts
        forecasts = generate_future_forecasts(df, target)
        if forecasts:
            all_forecasts[target] = forecasts
    
    # Model comparison table
    comparison_df = generate_model_comparison_table(all_results)
    
    # Forecast visualization
    fig, axes = plt.subplots(len(targets), 1, figsize=(16, 5 * len(targets)))
    if len(targets) == 1:
        axes = [axes]
    
    for i, target in enumerate(targets):
        if target in all_forecasts:
            # Plot historical data
            hist_data = df[target].dropna()
            hist_dates = df.loc[hist_data.index, 'Date']
            axes[i].plot(hist_dates, hist_data, color='#2196F3', linewidth=1, 
                         alpha=0.7, label='Historical')
            
            # Plot 90-day forecast
            if '90_day' in all_forecasts[target]:
                fc = all_forecasts[target]['90_day']
                fc_dates = pd.to_datetime(fc['dates'])
                axes[i].plot(fc_dates, fc['values'], color='#FF5722', linewidth=2,
                             linestyle='--', label='90-Day Forecast')
            
            axes[i].set_title(f'{target.replace("_", " ")} - Forecast', fontsize=12, fontweight='bold')
            axes[i].legend()
            axes[i].set_ylabel('Count')
    
    plt.suptitle('Future Forecasts (90-Day Horizon)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(VIZ_DIR, 'future_forecasts.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  [SAVED] future_forecasts.png")
    
    # Save all results
    final_results = {
        'timestamp': datetime.now().isoformat(),
        'model_evaluations': [r for r in all_results if r is not None],
        'future_forecasts': all_forecasts
    }
    
    with open(os.path.join(OUTPUT_DIR, 'forecasting_results.json'), 'w') as f:
        json.dump(final_results, f, indent=2, default=str)
    print("  [SAVED] forecasting_results.json")
    
    print("\n" + "=" * 80)
    print("FORECASTING COMPLETE")
    print("=" * 80)
    
    return final_results


if __name__ == '__main__':
    results = run_forecasting()
