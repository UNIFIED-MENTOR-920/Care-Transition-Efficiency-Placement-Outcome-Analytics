import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { PlotlyChart } from '../components/charts/PlotlyChart';
import { useAppStore } from '../store/useAppStore';
import { GitCompare, ArrowRight, Shield, Heart, UserCheck } from 'lucide-react';

export const CarePipeline: React.FC = () => {
  const { startDate, endDate } = useAppStore();

  const { data: seriesData } = useQuery({
    queryKey: ['timeSeries', startDate, endDate],
    queryFn: () => api.getTimeSeries(startDate, endDate),
  });

  const series = seriesData?.series || [];

  const dateX = series.map((s) => s.date || '');
  const cbpCustodyY = series.map((s) => s.in_cbp_custody || 0);
  const hhsCareY = series.map((s) => s.in_hhs_care || 0);

  const lastRecord = series.length > 0 ? series[series.length - 1] : null;

  const stackedFlowData = [
    {
      x: dateX,
      y: cbpCustodyY,
      name: 'Stage 2: CBP Custody',
      type: 'scatter',
      mode: 'none',
      stackgroup: 'one',
      fillcolor: 'rgba(255, 87, 34, 0.6)',
    },
    {
      x: dateX,
      y: hhsCareY,
      name: 'Stage 4: HHS Shelter Care',
      type: 'scatter',
      mode: 'none',
      stackgroup: 'one',
      fillcolor: 'rgba(108, 99, 255, 0.6)',
    },
  ];

  const stageComparisonData = [
    {
      x: ['Stage 1: Apprehended', 'Stage 2: CBP Custody', 'Stage 3: Transferred', 'Stage 4: HHS Care', 'Stage 5: Discharged'],
      y: [
        series.reduce((a, b) => a + (b.apprehended_cbp || 0), 0),
        lastRecord?.in_cbp_custody ?? 0,
        series.reduce((a, b) => a + (b.transferred_out_cbp || 0), 0),
        lastRecord?.in_hhs_care ?? 0,
        series.reduce((a, b) => a + (b.discharged_hhs || 0), 0),
      ],
      type: 'bar',
      marker: {
        color: ['#FF5722', '#FF9800', '#FFC107', '#6C63FF', '#00D4AA'],
      },
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold text-gray-100">Care Pipeline Modeling</h1>
          <p className="text-xs text-gray-400">End-to-end child transition modeling across border patrol, holding facilities, and care placement</p>
        </div>
        <Badge variant="purple">5-Stage Pipeline Engine</Badge>
      </div>

      {/* Stage Flow Stepper Header */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
        <div className="p-4 rounded-xl bg-white/5 border border-white/10 text-center">
          <div className="text-[10px] text-gray-400 font-bold uppercase tracking-wider mb-1">Stage 1</div>
          <div className="text-xs font-bold text-gray-100 flex items-center justify-center gap-1">
            <span>Apprehension</span>
            <ArrowRight className="w-3.5 h-3.5 text-gray-500" />
          </div>
        </div>

        <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/20 text-center">
          <div className="text-[10px] text-amber-400 font-bold uppercase tracking-wider mb-1">Stage 2</div>
          <div className="text-xs font-bold text-gray-100 flex items-center justify-center gap-1">
            <Shield className="w-3.5 h-3.5 text-amber-400" />
            <span>CBP Custody</span>
            <ArrowRight className="w-3.5 h-3.5 text-gray-500" />
          </div>
        </div>

        <div className="p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-center">
          <div className="text-[10px] text-indigo-400 font-bold uppercase tracking-wider mb-1">Stage 3</div>
          <div className="text-xs font-bold text-gray-100 flex items-center justify-center gap-1">
            <GitCompare className="w-3.5 h-3.5 text-indigo-400" />
            <span>Transfer Out</span>
            <ArrowRight className="w-3.5 h-3.5 text-gray-500" />
          </div>
        </div>

        <div className="p-4 rounded-xl bg-brand-500/10 border border-brand-500/20 text-center">
          <div className="text-[10px] text-brand-400 font-bold uppercase tracking-wider mb-1">Stage 4</div>
          <div className="text-xs font-bold text-gray-100 flex items-center justify-center gap-1">
            <Heart className="w-3.5 h-3.5 text-brand-400" />
            <span>HHS Shelter Care</span>
            <ArrowRight className="w-3.5 h-3.5 text-gray-500" />
          </div>
        </div>

        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-center">
          <div className="text-[10px] text-emerald-400 font-bold uppercase tracking-wider mb-1">Stage 5</div>
          <div className="text-xs font-bold text-gray-100 flex items-center justify-center gap-1">
            <UserCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Discharge Placement</span>
          </div>
        </div>
      </div>

      <Card>
        <h3 className="text-base font-bold text-gray-100 mb-2">Active System Population Stack</h3>
        <p className="text-xs text-gray-400 mb-4">Total active children residing in CBP custody vs HHS shelter network over time.</p>
        <PlotlyChart data={stackedFlowData} layout={{ height: 380, yaxis: { title: 'Child Population' } }} />
      </Card>

      <Card>
        <h3 className="text-base font-bold text-gray-100 mb-2">Pipeline Stage Volume Breakdown</h3>
        <PlotlyChart data={stageComparisonData} layout={{ height: 360, yaxis: { title: 'Volume / Current Load' } }} />
      </Card>
    </div>
  );
};
