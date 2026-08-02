import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { Zap, AlertCircle } from 'lucide-react';

export const TransferEfficiency: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
  });

  const series = seriesData?.series || [];

  const dateX = series.map((s) => s.date);
  const apprehensionsY = series.map((s) => s.apprehended_cbp);
  const transfersY = series.map((s) => s.transferred_out_cbp);
  const backlogY = series.map((s) => s.backlog_rate);

  const transferVsApprehensionData = [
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
      line: { color: '#00D4AA', width: 2.5 },
    },
  ];

  const backlogAccumulationData = [
    {
      x: dateX,
      y: backlogY,
      type: 'scatter',
      mode: 'lines+markers',
      name: 'Backlog Accumulation Rate',
      line: { color: '#FF6B6B', width: 2 },
      marker: { size: 4 },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Transfer Efficiency & Bottleneck Lag</h1>
          <p className="text-xs text-gray-400">Inter-agency transition velocity between Department of Homeland Security (CBP) and HHS (ORR)</p>
        </div>
        <Badge variant="yellow">CBP-to-HHS Velocity Engine</Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100">Apprehension vs Transfer Out Velocity</h3>
            <Zap className="w-5 h-5 text-teal-accent" />
          </div>
          <PlotlyChart data={transferVsApprehensionData} layout={{ height: 360, yaxis: { title: 'Child Count' } }} />
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-gray-100">Daily Backlog Accumulation Rate</h3>
            <AlertCircle className="w-5 h-5 text-rose-400" />
          </div>
          <PlotlyChart data={backlogAccumulationData} layout={{ height: 360, yaxis: { title: 'Backlog Rate (CBP - Transfers)' } }} />
        </Card>
      </div>
    </div>
  );
};
