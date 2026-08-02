import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  BarChart3,
  GitCompare,
  Zap,
  TrendingUp,
  AlertTriangle,
  CalendarDays,
  Sparkles,
  FileText,
  Sliders,
  Database
} from 'lucide-react';
import { useAppStore } from '../../store/useAppStore';

const NAV_ITEMS = [
  { path: '/', label: 'Executive Home', icon: LayoutDashboard },
  { path: '/kpis', label: 'KPI Analytics', icon: BarChart3 },
  { path: '/pipeline', label: 'Care Pipeline', icon: GitCompare },
  { path: '/transfer-efficiency', label: 'Transfer Efficiency', icon: Zap },
  { path: '/outcomes', label: 'Outcome Analytics', icon: TrendingUp },
  { path: '/bottlenecks', label: 'Bottleneck Alerts', icon: AlertTriangle },
  { path: '/trends', label: 'Trend Analysis', icon: CalendarDays },
  { path: '/forecasting', label: 'AI Forecasting', icon: Sparkles },
  { path: '/insights', label: 'Executive Insights', icon: FileText },
];

export const Sidebar: React.FC = () => {
  const {
    startDate,
    endDate,
    setDateRange,
    terThreshold,
    backlogThreshold,
    cuThreshold,
    setThresholds
  } = useAppStore();

  return (
    <aside className="w-64 flex-shrink-0 bg-[#12141D] dark:bg-[#12141D] light:bg-white border-r border-white/10 dark:border-white/10 light:border-gray-200 flex flex-col h-screen sticky top-0 z-30 overflow-y-auto">
      {/* Brand Header */}
      <div className="p-6 border-b border-white/10 text-center">
        <div className="inline-flex items-center justify-center p-3 rounded-2xl bg-brand-500/10 text-brand-500 mb-2 border border-brand-500/20">
          <span className="text-3xl">🏥</span>
        </div>
        <h1 className="text-lg font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-brand-500 via-indigo-400 to-teal-accent">
          CareFlow AI
        </h1>
        <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mt-0.5">
          Enterprise Transition SaaS v2.0
        </p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        <div className="px-3 mb-2 text-[10px] font-bold text-gray-400 uppercase tracking-widest">
          Navigation Menu
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition-all duration-200 ${
                  isActive
                    ? 'bg-gradient-to-r from-brand-500 to-indigo-600 text-white shadow-md shadow-brand-500/20 border border-brand-500/30'
                    : 'text-gray-400 hover:text-white hover:bg-white/5'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}

        <div className="pt-4 border-t border-white/10 my-4" />

        {/* Global Date Filter */}
        <div className="px-3 mb-4">
          <div className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-2 flex items-center gap-1.5">
            <CalendarDays className="w-3.5 h-3.5 text-brand-500" />
            Date Range Filter
          </div>
          <div className="space-y-2">
            <div>
              <label className="text-[10px] text-gray-400">Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setDateRange(e.target.value, endDate)}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-2.5 py-1.5 text-xs text-gray-200 focus:outline-none focus:border-brand-500"
              />
            </div>
            <div>
              <label className="text-[10px] text-gray-400">End Date</label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setDateRange(startDate, e.target.value)}
                className="w-full bg-white/5 border border-white/10 rounded-lg px-2.5 py-1.5 text-xs text-gray-200 focus:outline-none focus:border-brand-500"
              />
            </div>
          </div>
        </div>

        {/* Alert Threshold Customizer */}
        <div className="px-3 mb-4">
          <div className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-2 flex items-center gap-1.5">
            <Sliders className="w-3.5 h-3.5 text-teal-accent" />
            Alert Thresholds
          </div>
          <div className="space-y-3 bg-white/5 p-3 rounded-xl border border-white/10 text-xs">
            <div>
              <div className="flex justify-between text-[10px] text-gray-300 mb-1">
                <span>TER Target</span>
                <span className="font-bold text-brand-500">{(terThreshold * 100).toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="0.1"
                max="0.9"
                step="0.05"
                value={terThreshold}
                onChange={(e) => setThresholds(parseFloat(e.target.value), backlogThreshold, cuThreshold)}
                className="w-full h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-brand-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-[10px] text-gray-300 mb-1">
                <span>Backlog Max</span>
                <span className="font-bold text-amber-400">{backlogThreshold}</span>
              </div>
              <input
                type="range"
                min="10"
                max="100"
                step="5"
                value={backlogThreshold}
                onChange={(e) => setThresholds(terThreshold, parseFloat(e.target.value), cuThreshold)}
                className="w-full h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-amber-400"
              />
            </div>

            <div>
              <div className="flex justify-between text-[10px] text-gray-300 mb-1">
                <span>Capacity Max</span>
                <span className="font-bold text-rose-400">{(cuThreshold * 100).toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="0.5"
                max="0.95"
                step="0.05"
                value={cuThreshold}
                onChange={(e) => setThresholds(terThreshold, backlogThreshold, parseFloat(e.target.value))}
                className="w-full h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-rose-400"
              />
            </div>
          </div>
        </div>
      </nav>

      {/* Data Source Badge */}
      <div className="p-4 border-t border-white/10">
        <div className="flex items-center gap-2 px-3 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold">
          <Database className="w-4 h-4" />
          <span>FastAPI Engine Active</span>
        </div>
      </div>
    </aside>
  );
};
