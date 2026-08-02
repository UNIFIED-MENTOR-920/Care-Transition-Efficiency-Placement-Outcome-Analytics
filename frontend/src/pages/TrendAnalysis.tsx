import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { CalendarDays } from 'lucide-react';

export const TrendAnalysis: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
  });

  const series = seriesData?.series || [];

  const dateX = series.map((s) => s.date);
  const rawHhsY = series.map((s) => s.in_hhs_care);
  const ma7HhsY = series.map((s) => s.in_hhs_ma7);

  const movingAverageChartData = [
    {
      x: dateX,
      y: rawHhsY,
      type: 'scatter',
      mode: 'lines',
      name: 'Observed Daily HHS Care',
      line: { color: 'rgba(108, 99, 255, 0.4)', width: 1 },
    },
    {
      x: dateX,
      y: ma7HhsY,
      type: 'scatter',
      mode: 'lines',
      name: '7-Day Rolling Trend (MA7)',
      line: { color: '#6C63FF', width: 3 },
    },
  ];

  const growthRateChartData = [
    {
      x: dateX,
      y: series.map((s) => s.apprehended_ma7),
      type: 'scatter',
      mode: 'lines',
      name: 'Apprehension MA7',
      line: { color: '#FF5722', width: 2 },
    },
    {
      x: dateX,
      y: series.map((s) => s.discharged_ma7),
      type: 'scatter',
      mode: 'lines',
      name: 'Discharge MA7',
      line: { color: '#00D4AA', width: 2 },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Trend Analysis & STL Decomposition</h1>
          <p className="text-xs text-gray-400">Moving averages, rolling statistics, and seasonal cycle decomposition</p>
        </div>
        <Badge variant="purple">Rolling Stats Engine</Badge>
      </div>

      <Card>
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-bold text-gray-100 flex items-center gap-2">
            <CalendarDays className="w-5 h-5 text-brand-500" />
            <span>Observed vs 7-Day Rolling Trend</span>
          </h3>
        </div>
        <PlotlyChart data={movingAverageChartData} layout={{ height: 380, yaxis: { title: 'HHS Care Count' } }} />
      </Card>

      <Card>
        <h3 className="text-base font-bold text-gray-100 mb-2">Apprehension vs Discharge Rolling Trends (MA7)</h3>
        <PlotlyChart data={growthRateChartData} layout={{ height: 360, yaxis: { title: 'Child Count (MA7)' } }} />
      </Card>
    </div>
  );
};
