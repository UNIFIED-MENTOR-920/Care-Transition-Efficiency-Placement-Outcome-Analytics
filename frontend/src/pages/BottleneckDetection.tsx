import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { INITIAL_ALERTS } from '../services/dataFallback';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { Sliders, Play, CheckCircle2, ShieldAlert } from 'lucide-react';

export const BottleneckDetection: React.FC = () => {
  const { terThreshold = 0.35, backlogThreshold = 30, cuThreshold = 0.85, setThresholds } = useAppStore();

  const [clearanceDays, setClearanceDays] = useState(14);
  const [apprehensionChange, setApprehensionChange] = useState(20);
  const [transferChange, setTransferChange] = useState(-10);

  const { data: alertsData } = useQuery({
    queryKey: ['alerts', terThreshold, backlogThreshold, cuThreshold],
    queryFn: () => api.getAlerts(terThreshold, backlogThreshold, cuThreshold),
    initialData: { alerts: INITIAL_ALERTS },
  });

  const { data: planData } = useQuery({
    queryKey: ['optimizationPlan', clearanceDays],
    queryFn: () => api.getOptimizationPlan(clearanceDays),
    initialData: {
      current_cbp_custody: 18,
      current_hhs_care: 2484,
      target_clearance_days: clearanceDays,
      recommended_daily_transfers: 12.5,
      transfer_capacity_gap: 1.5,
      recommended_daily_discharges: 15.0,
      discharge_capacity_gap: 1.0,
      status: 'OPTIMAL'
    },
  });

  const { data: simData } = useQuery({
    queryKey: ['simulation', apprehensionChange, transferChange],
    queryFn: () => api.runSimulation(apprehensionChange, transferChange, 30),
    initialData: {
      simulation_days: 30,
      apprehension_change_pct: apprehensionChange,
      transfer_capacity_change_pct: transferChange,
      projected_cbp_custody: Array.from({ length: 30 }, (_, i) => Math.round(18 + i * 1.2)),
      projected_hhs_care: Array.from({ length: 30 }, (_, i) => Math.round(2484 + i * 2.1)),
      final_cbp_custody: 54,
      final_hhs_care: 2547
    },
  });

  const alerts = alertsData?.alerts ?? INITIAL_ALERTS;
  const simCbp = simData?.projected_cbp_custody ?? [];
  const simHhs = simData?.projected_hhs_care ?? [];
  const simDaysX = Array.from({ length: simCbp.length }, (_, i) => `Day ${i + 1}`);

  const simChartData = [
    {
      x: simDaysX,
      y: simCbp,
      type: 'scatter',
      mode: 'lines+markers',
      name: 'Projected CBP Custody',
      line: { color: '#FF5722', width: 2.5 },
    },
    {
      x: simDaysX,
      y: simHhs,
      type: 'scatter',
      mode: 'lines+markers',
      name: 'Projected HHS Shelter Load',
      line: { color: '#6C63FF', width: 2.5 },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Bottleneck Detection & Optimization Engine</h1>
          <p className="text-xs text-gray-400">Real-time risk monitors, capacity clearance targets, and what-if surge simulation</p>
        </div>
        <Badge variant="red">Real-Time Risk Engine</Badge>
      </div>

      {/* Threshold Control Panel */}
      <Card className="border-amber-500/30 bg-amber-500/5">
        <div className="flex items-center gap-2 mb-4">
          <Sliders className="w-5 h-5 text-amber-400" />
          <h3 className="text-base font-bold text-gray-100">Live Threshold Customizer</h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div>
            <label className="text-xs font-semibold text-gray-300 block mb-1">
              TER Alert Floor: <span className="text-brand-500 font-bold">{((terThreshold ?? 0.35) * 100).toFixed(0)}%</span>
            </label>
            <input
              type="range"
              min="0.1"
              max="0.9"
              step="0.05"
              value={terThreshold}
              onChange={(e) => setThresholds(parseFloat(e.target.value), backlogThreshold, cuThreshold)}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-brand-500"
            />
            <p className="text-[10px] text-gray-400 mt-1">Alert if Transfer Efficiency drops below this threshold.</p>
          </div>

          <div>
            <label className="text-xs font-semibold text-gray-300 block mb-1">
              Backlog Accumulation Limit: <span className="text-amber-400 font-bold">{backlogThreshold} children/day</span>
            </label>
            <input
              type="range"
              min="10"
              max="100"
              step="5"
              value={backlogThreshold}
              onChange={(e) => setThresholds(terThreshold, parseFloat(e.target.value), cuThreshold)}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-amber-400"
            />
            <p className="text-[10px] text-gray-400 mt-1">Alert if daily backlog rate exceeds this limit.</p>
          </div>

          <div>
            <label className="text-xs font-semibold text-gray-300 block mb-1">
              Capacity Utilization Ceiling: <span className="text-rose-400 font-bold">{((cuThreshold ?? 0.85) * 100).toFixed(0)}%</span>
            </label>
            <input
              type="range"
              min="0.5"
              max="0.95"
              step="0.05"
              value={cuThreshold}
              onChange={(e) => setThresholds(terThreshold, backlogThreshold, parseFloat(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-rose-400"
            />
            <p className="text-[10px] text-gray-400 mt-1">Alert if shelter capacity utilization exceeds this ceiling.</p>
          </div>
        </div>
      </Card>

      {/* Active Alerts List */}
      <Card>
        <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-rose-400" />
          <span>Active Bottleneck Warnings ({alerts.length})</span>
        </h3>

        <div className="space-y-3">
          {alerts.map((alert) => (
            <div key={alert.id} className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-4">
              <div className="p-2.5 rounded-xl bg-rose-500 text-white font-extrabold text-xs">
                {alert.severity}
              </div>
              <div className="flex-1">
                <div className="text-sm font-bold text-gray-100">{alert.metric}</div>
                <div className="text-xs text-gray-300 mt-1">{alert.message}</div>
                <div className="text-[10px] text-gray-400 mt-2">
                  Current Value: <span className="font-semibold text-rose-300">{alert.current_value}</span> | Target Threshold: <span className="font-semibold text-gray-300">{alert.threshold}</span>
                </div>
              </div>
            </div>
          ))}

          {alerts.length === 0 && (
            <div className="p-6 text-center text-sm font-semibold text-emerald-400 bg-emerald-500/10 rounded-xl border border-emerald-500/20 flex items-center justify-center gap-2">
              <CheckCircle2 className="w-5 h-5" />
              <span>No critical bottlenecks detected under current threshold settings.</span>
            </div>
          )}
        </div>
      </Card>

      {/* Optimization Plan & What-If Simulator */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100">Capacity Clearance Plan</h3>
            <div className="flex items-center gap-2">
              <span className="text-xs text-gray-400">Window:</span>
              <select
                value={clearanceDays}
                onChange={(e) => setClearanceDays(parseInt(e.target.value))}
                className="bg-white/5 border border-white/10 rounded-lg px-2.5 py-1 text-xs text-gray-200 focus:outline-none focus:border-brand-500"
              >
                <option value={7}>7 Days</option>
                <option value={14}>14 Days</option>
                <option value={30}>30 Days</option>
              </select>
            </div>
          </div>

          <div className="space-y-4 text-xs">
            <div className="p-3.5 rounded-xl bg-white/5 border border-white/10 flex justify-between items-center">
              <span className="text-gray-300">Target Clearance Window</span>
              <span className="font-bold text-brand-400">{planData?.target_clearance_days ?? clearanceDays} Days</span>
            </div>

            <div className="p-3.5 rounded-xl bg-white/5 border border-white/10 flex justify-between items-center">
              <span className="text-gray-300">Required Daily Transfers</span>
              <span className="font-bold text-teal-accent">{planData?.recommended_daily_transfers ?? 12.5} / day</span>
            </div>

            <div className="p-3.5 rounded-xl bg-white/5 border border-white/10 flex justify-between items-center">
              <span className="text-gray-300">Required Daily Discharges</span>
              <span className="font-bold text-indigo-400">{planData?.recommended_daily_discharges ?? 15.0} / day</span>
            </div>

            <div className="p-3.5 rounded-xl bg-amber-500/10 border border-amber-500/20 flex justify-between items-center">
              <span className="text-amber-300 font-semibold">Transfer Capacity Gap</span>
              <span className="font-bold text-amber-400">{planData?.transfer_capacity_gap ?? 1.5} children/day</span>
            </div>
          </div>
        </Card>

        {/* Simulator Controls */}
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100 flex items-center gap-2">
              <Play className="w-4 h-4 text-teal-accent fill-teal-accent" />
              <span>What-If Surge Simulator</span>
            </h3>
            <Badge variant="purple">30-Day Simulation</Badge>
          </div>

          <div className="space-y-4 mb-4">
            <div>
              <div className="flex justify-between text-xs font-semibold mb-1">
                <span>Apprehension Surge Change</span>
                <span className="text-brand-500 font-bold">{apprehensionChange > 0 ? `+${apprehensionChange}` : apprehensionChange}%</span>
              </div>
              <input
                type="range"
                min="-50"
                max="100"
                step="5"
                value={apprehensionChange}
                onChange={(e) => setApprehensionChange(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-brand-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold mb-1">
                <span>Transfer Capacity Shift</span>
                <span className="text-teal-accent font-bold">{transferChange > 0 ? `+${transferChange}` : transferChange}%</span>
              </div>
              <input
                type="range"
                min="-50"
                max="100"
                step="5"
                value={transferChange}
                onChange={(e) => setTransferChange(parseInt(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-teal-accent"
              />
            </div>
          </div>

          <PlotlyChart data={simChartData} layout={{ height: 260, yaxis: { title: 'Projected Load' } }} />
        </Card>
      </div>
    </div>
  );
};
