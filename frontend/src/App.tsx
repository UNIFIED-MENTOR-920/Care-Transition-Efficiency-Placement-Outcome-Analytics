import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './contexts/AuthContext';
import { ErrorBoundary } from './components/ErrorBoundary';
import { MainLayout } from './components/layout/MainLayout';
import { Home } from './pages/Home';
import { KPIAnalytics } from './pages/KPIAnalytics';
import { CarePipeline } from './pages/CarePipeline';
import { TransferEfficiency } from './pages/TransferEfficiency';
import { OutcomeAnalytics } from './pages/OutcomeAnalytics';
import { BottleneckDetection } from './pages/BottleneckDetection';
import { TrendAnalysis } from './pages/TrendAnalysis';
import { Forecasting } from './pages/Forecasting';
import { ExecutiveInsights } from './pages/ExecutiveInsights';
import { Login } from './pages/Login';
import { Register } from './pages/Register';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      staleTime: 5 * 60 * 1000,
    },
  },
});

export const App: React.FC = () => {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/" element={<MainLayout />}>
                <Route index element={<Home />} />
                <Route path="kpis" element={<KPIAnalytics />} />
                <Route path="pipeline" element={<CarePipeline />} />
                <Route path="transfer-efficiency" element={<TransferEfficiency />} />
                <Route path="outcomes" element={<OutcomeAnalytics />} />
                <Route path="bottlenecks" element={<BottleneckDetection />} />
                <Route path="trends" element={<TrendAnalysis />} />
                <Route path="forecasting" element={<Forecasting />} />
                <Route path="insights" element={<ExecutiveInsights />} />
              </Route>
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  );
};

export default App;
