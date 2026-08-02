import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { TrendingUp, Award, UserCheck } from 'lucide-react';

export const OutcomeAnalytics: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
  });

  const series = seriesData?.series || [];

  const dateX = series.map((s) => s.date);
  const dischargesY = series.map((s) => s.discharged_hhs);
  const dischargeMa7Y = series.map((s) => s.discharged_ma7);
  const throughputY = series.map((s) => s.throughput);

  const dischargeTrendData = [
    {
      x: dateX,
      y: dischargesY,
      type: 'scatter',
      mode: 'lines',
      name: 'Daily Discharges',
      line: { color: 'rgba(0, 212, 170, 0.4)', width: 1 },
    },
    {
      x: dateX,
      y: dischargeMa7Y,
      type: 'scatter',
      mode: 'lines',
      name: '7-Day Moving Average',
      line: { color: '#00D4AA', width: 3 },
    },
  ];

  const throughputData = [
    {
      x: dateX,
      y: throughputY,
      type: 'scatter',
      mode: 'lines',
      name: 'Pipeline Throughput Index',
      line: { color: '#6C63FF', width: 2.5 },
      fill: 'tozeroy',
      fillcolor: 'rgba(108, 99, 255, 0.08)',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Outcome & Placement Analytics</h1>
          <p className="text-xs text-gray-400">Discharge velocity, family sponsor placement stability, and cumulative program throughput</p>
        </div>
        <Badge variant="green">Placement Stability Engine</Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100">Discharge Volume & 7-Day Trend</h3>
            <UserCheck className="w-5 h-5 text-teal-accent" />
          </div>
          <PlotlyChart data={dischargeTrendData} layout={{ height: 360, yaxis: { title: 'Discharged Children' } }} />
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100">Pipeline Throughput Ratio</h3>
            <Award className="w-5 h-5 text-brand-500" />
          </div>
          <PlotlyChart data={throughputData} layout={{ height: 360, yaxis: { title: 'Throughput Ratio' } }} />
        </Card>
      </div>
    </div>
  );
};
