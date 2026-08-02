import React, { useState } from 'react';
import createPlotlyComponent from 'react-plotly.js/factory';
import Plotly from 'plotly.js-dist-min';
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';
import { useAppStore } from '../../store/useAppStore';

const Plot = createPlotlyComponent(Plotly);

interface PlotlyChartProps {
  data?: any[];
  layout?: any;
  config?: any;
  style?: React.CSSProperties;
  className?: string;
}

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data = [],
  layout = {},
  config = {},
  style = { width: '100%', height: '380px' },
  className = ''
}) => {
  const { theme } = useAppStore();
  const isDark = theme === 'dark';
  const [plotlyFailed, setPlotlyFailed] = useState(false);

  // Guarantee safe data array
  const safeData = Array.isArray(data)
    ? data.filter(Boolean).map((trace) => ({
        ...trace,
        x: Array.isArray(trace.x) ? trace.x : [],
        y: Array.isArray(trace.y) ? trace.y : []
      }))
    : [];

  // Empty state handling
  if (safeData.length === 0 || safeData.every((t) => t.x.length === 0)) {
    return (
      <div
        className={`w-full flex items-center justify-center bg-white/5 rounded-xl border border-white/10 text-xs text-gray-400 ${className}`}
        style={style}
      >
        <span className="animate-pulse">Loading Chart Metrics...</span>
      </div>
    );
  }

  const defaultLayout = {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: {
      family: 'Inter, sans-serif',
      color: isDark ? '#FAFAFA' : '#1E293B',
      size: 11
    },
    xaxis: {
      gridcolor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.08)',
      zerolinecolor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.15)',
    },
    yaxis: {
      gridcolor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.08)',
      zerolinecolor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.15)',
    },
    legend: {
      bgcolor: 'rgba(0,0,0,0)',
      font: { size: 10, color: isDark ? '#A0A4B8' : '#64748B' }
    },
    margin: { l: 45, r: 20, t: 30, b: 40 },
    hoverlabel: {
      bgcolor: isDark ? '#1A1D29' : '#FFFFFF',
      font: { family: 'Inter', size: 11, color: isDark ? '#FAFAFA' : '#1E293B' }
    },
    autosize: true,
    ...layout
  };

  const defaultConfig = {
    responsive: true,
    displayModeBar: false,
    ...config
  };

  // Convert Plotly dataset format to Recharts format
  const convertToRecharts = () => {
    if (safeData.length === 0) return [];
    const firstTrace = safeData[0];
    const dates = firstTrace.x || [];
    return dates.map((dateVal: string, idx: number) => {
      const point: Record<string, any> = { date: dateVal };
      safeData.forEach((trace) => {
        if (trace.y && trace.y[idx] !== undefined) {
          point[trace.name || 'Value'] = trace.y[idx];
        }
      });
      return point;
    });
  };

  if (plotlyFailed) {
    const rechartsData = convertToRecharts();
    const colors = ['#6C63FF', '#00D4AA', '#FF5722', '#FFC107', '#4ECDC4', '#E91E63'];

    return (
      <div className={`w-full ${className}`} style={style}>
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={rechartsData}>
            <CartesianGrid strokeDasharray="3 3" stroke={isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.08)'} />
            <XAxis dataKey="date" tick={{ fontSize: 10, fill: isDark ? '#A0A4B8' : '#64748B' }} />
            <YAxis tick={{ fontSize: 10, fill: isDark ? '#A0A4B8' : '#64748B' }} />
            <Tooltip
              contentStyle={{
                backgroundColor: isDark ? '#1A1D29' : '#FFFFFF',
                borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)',
                borderRadius: '8px',
                fontSize: '11px'
              }}
            />
            <Legend wrapperStyle={{ fontSize: '11px' }} />
            {safeData.map((trace, i) => {
              const name = trace.name || `Series ${i + 1}`;
              const color = trace.line?.color || colors[i % colors.length];
              if (trace.type === 'bar') {
                return <Bar key={name} dataKey={name} fill={color} radius={[4, 4, 0, 0]} />;
              }
              return <Line key={name} type="monotone" dataKey={name} stroke={color} strokeWidth={2} dot={false} />;
            })}
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    );
  }

  try {
    return (
      <div className={`w-full relative ${className}`}>
        <Plot
          data={safeData}
          layout={defaultLayout}
          config={defaultConfig}
          style={style}
          useResizeHandler={true}
          onError={() => setPlotlyFailed(true)}
        />
      </div>
    );
  } catch (e) {
    setPlotlyFailed(true);
    return null;
  }
};
