import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { Sparkles, Brain, Sliders, RefreshCw } from 'lucide-react';

export const Forecasting: React.FC = () => {
  const [target, setTarget] = useState('In_HHS_Care');
  const [horizon, setHorizon] = useState(30);

  const { data: forecastData, isLoading, refetch } = useQuery({
    queryKey: ['forecast', target, horizon],
    queryFn: () => api.getForecast(target, horizon),
  });

  const dates = forecastData?.dates || [];
  const dampedHolt = forecastData?.damped_holt?.values || [];
  const upper95 = forecastData?.damped_holt?.upper_95 || [];
  const lower95 = forecastData?.damped_holt?.lower_95 || [];
  const linearTrend = forecastData?.linear_trend?.values || [];
  const rfVals = forecastData?.random_forest?.values || [];
  const xgbVals = forecastData?.xgboost?.values || [];
  const ensemble = forecastData?.ensemble_mean || [];

  const chartData = [
    // Confidence Band Lower
    {
      x: dates,
      y: lower95,
      type: 'scatter',
      mode: 'lines',
      name: 'Lower 95% Bound',
      line: { color: 'transparent' },
      showlegend: false,
    },
    // Confidence Band Upper
    {
      x: dates,
      y: upper95,
      type: 'scatter',
      mode: 'lines',
      name: '95% Confidence Band',
      fill: 'tonexty',
      fillcolor: 'rgba(108, 99, 255, 0.15)',
      line: { color: 'transparent' },
    },
    {
      x: dates,
      y: ensemble,
      type: 'scatter',
      mode: 'lines+markers',
      name: 'Ensemble AI Mean',
      line: { color: '#00D4AA', width: 3.5 },
      marker: { size: 5 },
    },
    {
      x: dates,
      y: dampedHolt,
      type: 'scatter',
      mode: 'lines',
      name: 'Damped Holt / ExpSmoothing',
      line: { color: '#6C63FF', width: 2, dash: 'dot' },
    },
    {
      x: dates,
      y: rfVals,
      type: 'scatter',
      mode: 'lines',
      name: 'Random Forest Regressor',
      line: { color: '#FF9800', width: 2 },
    },
    {
      x: dates,
      y: xgbVals,
      type: 'scatter',
      mode: 'lines',
      name: 'XGBoost Regressor',
      line: { color: '#E91E63', width: 2 },
    },
    {
      x: dates,
      y: linearTrend,
      type: 'scatter',
      mode: 'lines',
      name: 'Linear Trend',
      line: { color: '#9C27B0', width: 1.5, dash: 'dash' },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">AI Multi-Model Forecasting Engine</h1>
          <p className="text-xs text-gray-400">Multi-horizon predictive modeling utilizing Damped Holt, Random Forest, XGBoost, and Ensemble AI</p>
        </div>
        <Badge variant="purple">ML Engine 2.0</Badge>
      </div>

      {/* Forecast Controls */}
      <Card className="bg-gradient-to-r from-brand-500/10 via-indigo-600/5 to-teal-accent/10 border-brand-500/30">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Sliders className="w-5 h-5 text-brand-500" />
            <h3 className="text-base font-bold text-gray-100">Forecast Configuration</h3>
          </div>
          <button
            onClick={() => refetch()}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-white/5 hover:bg-white/10 text-gray-300 text-xs font-semibold rounded-lg border border-white/10"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Re-Run AI Models</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="text-xs font-semibold text-gray-300 block mb-2">Target Metric</label>
            <div className="grid grid-cols-2 gap-2">
              {[
                { id: 'In_HHS_Care', label: 'HHS Care Load' },
                { id: 'Transferred_Out_CBP', label: 'Transfers Out' },
                { id: 'Discharged_HHS', label: 'Discharges' },
                { id: 'Apprehended_CBP', label: 'Apprehensions' },
              ].map((item) => (
                <button
                  key={item.id}
                  onClick={() => setTarget(item.id)}
                  className={`px-3 py-2 rounded-xl text-xs font-bold transition-all ${
                    target === item.id
                      ? 'bg-brand-500 text-white shadow-lg shadow-brand-500/25 border border-brand-400'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10'
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-xs font-semibold text-gray-300 block mb-2">Forecast Horizon (Days)</label>
            <div className="grid grid-cols-5 gap-2">
              {[30, 60, 90, 180, 365].map((d) => (
                <button
                  key={d}
                  onClick={() => setHorizon(d)}
                  className={`px-3 py-2 rounded-xl text-xs font-bold transition-all ${
                    horizon === d
                      ? 'bg-teal-accent text-gray-900 shadow-lg shadow-teal-accent/25'
                      : 'bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10'
                  }`}
                >
                  {d}d
                </button>
              ))}
            </div>
          </div>
        </div>
      </Card>

      {/* Plotly Multi-Model Chart */}
      <Card>
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Brain className="w-5 h-5 text-teal-accent" />
            <h3 className="text-base font-bold text-gray-100">
              {horizon}-Day Multi-Model Prediction ({target.replace('_', ' ')})
            </h3>
          </div>
          <Badge variant="green">Linear R²: {forecastData?.linear_trend?.r2_score || 0}</Badge>
        </div>

        {isLoading ? (
          <div className="h-96 flex items-center justify-center text-brand-500 font-semibold animate-pulse gap-2">
            <Sparkles className="w-5 h-5 animate-spin" />
            <span>Fitting Time-Series Models & Cross-Validating...</span>
          </div>
        ) : (
          <PlotlyChart data={chartData} layout={{ height: 420, yaxis: { title: 'Projected Value' } }} />
        )}
      </Card>
    </div>
  );
};
