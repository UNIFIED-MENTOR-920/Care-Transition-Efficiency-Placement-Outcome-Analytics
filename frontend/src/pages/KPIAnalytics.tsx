import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { MetricCard } from '../components/ui/MetricCard';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { BarChart2, Activity, Zap, TrendingUp, Layers } from 'lucide-react';

export const KPIAnalytics: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: summary } = useQuery({
    queryKey: ['summary'],
    queryFn: api.getSummary,
  });

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
  });

  const latest = summary?.latest_metrics;
  const series = seriesData?.series || [];

  const dateX = series.map((s) => s.date);
  const terY = series.map((s) => s.ter);
  const deiY = series.map((s) => s.dei);
  const netFlowY = series.map((s) => s.net_flow);
  const throughputY = series.map((s) => s.throughput);

  const terPlotData = [
    {
      x: dateX,
      y: terY,
      type: 'scatter',
      mode: 'lines',
      name: 'Transfer Efficiency (TER)',
      line: { color: '#6C63FF', width: 2 },
    },
    {
      x: dateX,
      y: series.map(() => 0.35),
      type: 'scatter',
      mode: 'lines',
      name: 'Alert Target (35%)',
      line: { color: '#FF5722', width: 1.5, dash: 'dash' },
    },
  ];

  const deiPlotData = [
    {
      x: dateX,
      y: deiY,
      type: 'scatter',
      mode: 'lines',
      name: 'Discharge Effectiveness (DEI)',
      line: { color: '#00D4AA', width: 2 },
      fill: 'tozeroy',
      fillcolor: 'rgba(0, 212, 170, 0.08)',
    },
  ];

  const netFlowPlotData = [
    {
      x: dateX,
      y: netFlowY,
      type: 'bar',
      name: 'Net Flow (Apprehensions - Discharges)',
      marker: {
        color: netFlowY.map((v) => (v >= 0 ? '#FF6B6B' : '#00D4AA')),
      },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Operational KPI Analytics</h1>
          <p className="text-xs text-gray-400">Deep-dive performance metrics, ratio distributions, and net flow balances</p>
        </div>
        <Badge variant="purple">Ratio Engine v2.0</Badge>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Transfer Efficiency (TER)"
          value={`${((latest?.transfer_efficiency_ratio || 0) * 100).toFixed(2)}%`}
          subtext="Transfers Out / CBP Custody"
          icon={<Zap className="w-5 h-5 text-brand-500" />}
          accentColor="from-brand-500 to-indigo-600"
        />

        <MetricCard
          title="Discharge Effectiveness (DEI)"
          value={`${((latest?.discharge_effectiveness_index || 0) * 100).toFixed(4)}%`}
          subtext="Discharges / HHS Care"
          icon={<TrendingUp className="w-5 h-5 text-teal-accent" />}
          accentColor="from-teal-accent to-emerald-600"
        />

        <MetricCard
          title="Care Load Ratio"
          value={`${latest?.care_load_ratio || 0}x`}
          subtext="In HHS Care / Discharges"
          icon={<Layers className="w-5 h-5 text-indigo-400" />}
          accentColor="from-indigo-400 to-purple-600"
        />

        <MetricCard
          title="Daily Net Flow"
          value={`${latest?.net_flow || 0}`}
          subtext="Apprehensions - Discharges"
          icon={<Activity className="w-5 h-5 text-amber-400" />}
          accentColor="from-amber-400 to-orange-500"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <h3 className="text-base font-bold text-gray-100 mb-2">Transfer Efficiency Ratio (TER) Trend</h3>
          <PlotlyChart data={terPlotData} layout={{ height: 350, yaxis: { title: 'TER Ratio' } }} />
        </Card>

        <Card>
          <h3 className="text-base font-bold text-gray-100 mb-2">Discharge Effectiveness Index (DEI)</h3>
          <PlotlyChart data={deiPlotData} layout={{ height: 350, yaxis: { title: 'DEI Ratio' } }} />
        </Card>
      </div>

      <Card>
        <h3 className="text-base font-bold text-gray-100 mb-2">Daily Net System Flow Balance</h3>
        <p className="text-xs text-gray-400 mb-4">Positive values indicate system accumulation; negative values indicate net discharge clearance.</p>
        <PlotlyChart data={netFlowPlotData} layout={{ height: 380, yaxis: { title: 'Net Flow Count' } }} />
      </Card>
    </div>
  );
};
