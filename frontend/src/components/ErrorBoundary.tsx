import React, { Component, ErrorInfo, ReactNode } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('CareFlow AI ErrorBoundary caught an error:', error, errorInfo);
  }

  public render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-[#0E1117] flex items-center justify-center p-6 text-gray-100">
          <div className="glass-card max-w-md w-full p-8 text-center space-y-4 border border-rose-500/30">
            <div className="inline-flex p-3 rounded-2xl bg-rose-500/10 text-rose-400 border border-rose-500/20">
              <AlertTriangle className="w-8 h-8" />
            </div>
            <h2 className="text-xl font-extrabold text-white">Something Went Wrong</h2>
            <p className="text-xs text-gray-400 leading-relaxed">
              CareFlow AI recovered gracefully from a runtime interface error. Click below to reload the workspace.
            </p>
            <div className="p-3 bg-white/5 rounded-xl border border-white/10 text-[10px] text-rose-300 font-mono text-left overflow-x-auto">
              {this.state.error?.message || 'Unknown runtime error'}
            </div>
            <button
              onClick={() => window.location.reload()}
              className="w-full py-2.5 bg-gradient-to-r from-brand-500 to-indigo-600 hover:opacity-90 text-white text-xs font-bold rounded-xl shadow-lg flex items-center justify-center gap-2"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Reload Workspace</span>
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
