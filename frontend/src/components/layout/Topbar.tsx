import React from 'react';
import { useLocation } from 'react-router-dom';
import { Sun, Moon, Sparkles, Bell, Search, User as UserIcon, LogOut } from 'lucide-react';
import { useAppStore } from '../../store/useAppStore';
import { useAuth } from '../../contexts/AuthContext';

const PAGE_TITLES: Record<string, string> = {
  '/': 'Executive Command Center',
  '/kpis': 'Operational KPI Analytics',
  '/pipeline': 'Care Pipeline Dynamics',
  '/transfer-efficiency': 'Transfer Efficiency & Bottlenecks',
  '/outcomes': 'Outcome & Placement Analytics',
  '/bottlenecks': 'Real-Time Bottleneck Alerts',
  '/trends': 'Trend Analysis & STL Decomposition',
  '/forecasting': 'AI Forecasting Simulator',
  '/insights': 'Executive Briefings & Export',
};

export const Topbar: React.FC = () => {
  const location = useLocation();
  const title = PAGE_TITLES[location.pathname] || 'CareFlow AI';
  
  const { theme, toggleTheme, toggleCopilot } = useAppStore();
  const { user, signOut } = useAuth();

  return (
    <header className="h-16 border-b border-white/10 dark:border-white/10 light:border-gray-200 bg-[#0E1117]/80 dark:bg-[#0E1117]/80 light:bg-white/80 backdrop-blur-md sticky top-0 z-20 px-6 flex items-center justify-between">
      {/* Breadcrumbs & Title */}
      <div>
        <div className="flex items-center gap-2 text-[10px] uppercase tracking-wider text-gray-400 font-semibold mb-0.5">
          <span>Platform</span>
          <span>/</span>
          <span className="text-brand-500">{title}</span>
        </div>
        <h2 className="text-base font-bold text-gray-100">{title}</h2>
      </div>

      {/* Center Search */}
      <div className="hidden md:flex items-center relative w-80">
        <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          placeholder="Search metrics, forecasts, or insights..."
          className="w-full bg-white/5 border border-white/10 rounded-xl pl-9 pr-4 py-1.5 text-xs text-gray-200 focus:outline-none focus:border-brand-500 transition-all"
        />
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        {/* Copilot Launcher */}
        <button
          onClick={toggleCopilot}
          className="flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-brand-500 via-indigo-600 to-teal-accent text-white text-xs font-bold shadow-lg shadow-brand-500/25 hover:opacity-95 transition-all animate-pulse"
        >
          <Sparkles className="w-4 h-4" />
          <span>AI Copilot</span>
        </button>

        {/* Notifications */}
        <button className="relative p-2 rounded-xl bg-white/5 border border-white/10 text-gray-300 hover:bg-white/10 transition-all">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-rose-500 animate-ping" />
          <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-rose-500" />
        </button>

        {/* Theme Switcher */}
        <button
          onClick={toggleTheme}
          className="p-2 rounded-xl bg-white/5 border border-white/10 text-gray-300 hover:bg-white/10 transition-all"
          title="Toggle Dark/Light Mode"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-400" />}
        </button>

        {/* User Profile */}
        <div className="flex items-center gap-2 pl-2 border-l border-white/10">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-brand-500 to-teal-accent p-0.5">
            <div className="w-full h-full rounded-full bg-[#1A1D29] flex items-center justify-center text-xs font-bold text-white">
              {user?.displayName ? user.displayName.charAt(0).toUpperCase() : 'A'}
            </div>
          </div>
          <div className="hidden lg:block text-left">
            <div className="text-xs font-bold text-gray-200">
              {user?.displayName || 'Analyst'}
            </div>
            <div className="text-[10px] text-gray-400">Enterprise Mode</div>
          </div>
          {user && (
            <button
              onClick={signOut}
              className="p-1.5 text-gray-400 hover:text-rose-400 transition-colors ml-1"
              title="Sign Out"
            >
              <LogOut className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>
    </header>
  );
};
