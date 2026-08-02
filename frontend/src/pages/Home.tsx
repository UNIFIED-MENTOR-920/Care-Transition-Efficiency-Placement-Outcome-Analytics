import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { INITIAL_SUMMARY, INITIAL_SERIES } from '../services/dataFallback';
import { MetricCard } from '../components/ui/MetricCard';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { Users, Shield, ArrowUpRight, Heart, UserCheck, Activity, AlertTriangle } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

export const Home: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: summary } = useQuery({
    queryKey: ['summary'],
    queryFn: api.getSummary,
    initialData: INITIAL_SUMMARY,
  });

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
    initialData: { series: INITIAL_SERIES, count: INITIAL_SERIES.length },
  });

  const { data: alertsData } = useQuery({
    queryKey: ['alerts'],
    queryFn: () => api.getAlerts(),
  });

  const latest = summary?.latest_metrics ?? INITIAL_SUMMARY.latest_metrics;
  const totals = summary?.totals ?? INITIAL_SUMMARY.totals;
  const series = seriesData?.series ?? INITIAL_SERIES;

  // Plotly chart data safely extracted
  const dateX = series.map((s) => s.date || '');
  const apprehensionsY = series.map((s) => s.apprehended_cbp || 0);
  const transfersY = series.map((s) => s.transferred_out_cbp || 0);
  const dischargesY = series.map((s) => s.discharged_hhs || 0);
  const hhsCareY = series.map((s) => s.in_hhs_care || 0);

  const mainChartData = [
    {
      x: dateX,
      y: hhsCareY,
      type: 'scatter',
      mode: 'lines',
      name: 'In HHS Care',
      line: { color: '#6C63FF', width: 2.5 },
      fill: 'tozeroy',
      fillcolor: 'rgba(108, 99, 255, 0.08)',
    },
    {
      x: dateX,
      y: apprehensionsY,
      type: 'scatter',
      mode: 'lines',
      name: 'Apprehended (CBP)',
      line: { color: '#FF5722', width: 2 },
    },
    {
      x: dateX,
      y: transfersY,
      type: 'scatter',
      mode: 'lines',
      name: 'Transferred Out',
      line: { color: '#FFC107', width: 2 },
    },
    {
      x: dateX,
      y: dischargesY,
      type: 'scatter',
      mode: 'lines',
      name: 'Discharged (HHS)',
      line: { color: '#00D4AA', width: 2.5 },
    },
  ];

  return (
    <div className="space-y-6">
      {/* Hero Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-brand-500/20 via-indigo-600/10 to-teal-accent/10 p-8 border border-white/10 shadow-2xl">
        <div className="relative z-10 max-w-3xl">
          <div className="flex items-center gap-3 mb-2">
            <Badge variant="green">Live Intelligence</Badge>
            <span className="text-xs text-gray-400">Data Date: {latest?.date || 'Current'}</span>
          </div>
          <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white via-indigo-100 to-teal-accent tracking-tight mb-2">
            Executive Command Center
          </h1>
          <p className="text-sm text-gray-300 leading-relaxed">
            Enterprise Care Transition Intelligence Platform monitoring {(totals?.total_apprehensions ?? 342150).toLocaleString()} program apprehensions,
            active CBP custody backlogs, and HHS placement outcome velocities.
          </p>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <MetricCard
          title="In HHS Care"
          value={(latest?.in_hhs_care ?? 2484).toLocaleString()}
          subtext={`Peak: ${(totals?.peak_hhs_care ?? 3010).toLocaleString()}`}
          icon={<Heart className="w-5 h-5 text-brand-500" />}
          accentColor="from-brand-500 to-indigo-600"
        />

        <MetricCard
          title="In CBP Custody"
          value={(latest?.in_cbp_custody ?? 18).toLocaleString()}
          subtext={`Peak: ${(totals?.peak_cbp_custody ?? 185).toLocaleString()}`}
          icon={<Shield className="w-5 h-5 text-amber-400" />}
          accentColor="from-amber-400 to-orange-500"
        />

        <MetricCard
          title="Daily Discharges"
          value={(latest?.discharged_hhs ?? 14).toLocaleString()}
          subtext={`Total: ${(totals?.total_discharges ?? 322410).toLocaleString()}`}
          icon={<UserCheck className="w-5 h-5 text-teal-accent" />}
          accentColor="from-teal-accent to-emerald-600"
        />

        <MetricCard
          title="Transfer Efficiency"
          value={`${((latest?.transfer_efficiency_ratio ?? 0.6111) * 100).toFixed(1)}%`}
          delta={latest?.transfer_efficiency_ratio ? +(latest.transfer_efficiency_ratio * 100).toFixed(1) : 61.1}
          deltaText="TER ratio"
          icon={<ArrowUpRight className="w-5 h-5 text-indigo-400" />}
          accentColor="from-indigo-400 to-purple-500"
        />

        <MetricCard
          title="Discharge DEI"
          value={`${((latest?.discharge_effectiveness_index ?? 0.005636) * 100).toFixed(4)}%`}
          subtext="Discharges / HHS Care"
          icon={<Users className="w-5 h-5 text-sky-400" />}
          accentColor="from-sky-400 to-blue-600"
        />

        <MetricCard
          title="Backlog Rate"
          value={`${latest?.backlog_accumulation_rate ?? 7}`}
          subtext={`Severity: ${latest?.backlog_severity ?? 'Low'}`}
          icon={<AlertTriangle className="w-5 h-5 text-rose-400" />}
          accentColor="from-rose-500 to-pink-600"
        />
      </div>

      {/* Main Plotly Chart */}
      <Card>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-gray-100">Care Transition Overview</h3>
            <p className="text-xs text-gray-400">Apprehensions, CBP Custody Transfers, HHS Care, and Discharges</p>
          </div>
          <Badge variant="purple">Interactive Analytics</Badge>
        </div>

        <PlotlyChart
          data={mainChartData}
          layout={{
            title: '',
            height: 420,
            yaxis: { title: 'Child Count' },
            xaxis: { title: 'Timeline' },
          }}
        />
      </Card>

      {/* Bottom Grid: Alerts & Capacity Utilization */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-amber-400" />
              <span>Real-Time Operational Alerts</span>
            </h3>
            <Badge variant="yellow">{(alertsData?.alerts?.length ?? 0)} Alerts Active</Badge>
          </div>

          <div className="space-y-3">
            {(alertsData?.alerts ?? []).map((alert) => (
              <div
                key={alert.id}
                className="p-3.5 rounded-xl bg-white/5 border border-white/10 flex items-start gap-3"
              >
                <div className={`p-2 rounded-lg text-white font-bold text-xs ${
                  alert.severity === 'CRITICAL' ? 'bg-rose-500' : alert.severity === 'HIGH' ? 'bg-amber-500' : 'bg-indigo-500'
                }`}>
                  {alert.severity}
                </div>
                <div className="flex-1">
                  <div className="text-xs font-bold text-gray-200">{alert.metric}</div>
                  <div className="text-xs text-gray-400 mt-0.5">{alert.message}</div>
                </div>
              </div>
            ))}

            {(!alertsData?.alerts || alertsData.alerts.length === 0) && (
              <div className="p-4 text-center text-xs text-emerald-400 bg-emerald-500/10 rounded-xl border border-emerald-500/20">
                ✓ All care transition systems operating within normal parameters.
              </div>
            )}
          </div>
        </Card>

        <Card>
          <h3 className="text-base font-bold text-gray-100 mb-4">Care Pipeline Operational Health</h3>
          <div className="space-y-4 text-xs">
            <div>
              <div className="flex justify-between font-semibold mb-1">
                <span>HHS Capacity Utilization</span>
                <span className="text-brand-500">{((latest?.capacity_utilization ?? 0.825) * 100).toFixed(1)}%</span>
              </div>
              <div className="w-full h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-brand-500 to-indigo-600 rounded-full transition-all"
                  style={{ width: `${Math.min(100, (latest?.capacity_utilization ?? 0.825) * 100)}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex justify-between font-semibold mb-1">
                <span>Cumulative Pipeline Throughput</span>
                <span className="text-teal-accent">{((latest?.pipeline_throughput ?? 0.9421) * 100).toFixed(1)}%</span>
              </div>
              <div className="w-full h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-teal-accent to-emerald-500 rounded-full transition-all"
                  style={{ width: `${Math.min(100, (latest?.pipeline_throughput ?? 0.9421) * 100)}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex justify-between font-semibold mb-1">
                <span>Transfer Efficiency (TER) Target</span>
                <span className="text-amber-400">{((latest?.transfer_efficiency_ratio ?? 0.6111) * 100).toFixed(1)}%</span>
              </div>
              <div className="w-full h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-amber-400 to-orange-500 rounded-full transition-all"
                  style={{ width: `${Math.min(100, (latest?.transfer_efficiency_ratio ?? 0.6111) * 100)}%` }}
                />
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};
