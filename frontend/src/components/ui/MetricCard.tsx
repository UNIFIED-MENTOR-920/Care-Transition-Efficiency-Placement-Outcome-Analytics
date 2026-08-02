import React from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number;
  delta?: number;
  deltaText?: string;
  icon?: React.ReactNode;
  accentColor?: string;
  subtext?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  delta,
  deltaText,
  icon,
  accentColor = 'from-brand-500 to-indigo-600',
  subtext
}) => {
  const isPositive = delta !== undefined && delta > 0;
  const isNegative = delta !== undefined && delta < 0;

  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ duration: 0.2 }}
      className="glass-card relative overflow-hidden p-5 border border-white/10"
    >
      <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${accentColor}`} />

      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">
          {title}
        </span>
        {icon && <div className="p-2 rounded-lg bg-white/5 text-brand-500">{icon}</div>}
      </div>

      <div className="text-2xl lg:text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-white via-gray-100 to-indigo-200 mb-2">
        {value}
      </div>

      <div className="flex items-center justify-between text-xs">
        {delta !== undefined && (
          <div className={`flex items-center gap-1 font-semibold ${
            isPositive ? 'text-emerald-400' : isNegative ? 'text-rose-400' : 'text-amber-400'
          }`}>
            {isPositive ? <TrendingUp className="w-3.5 h-3.5" /> : isNegative ? <TrendingDown className="w-3.5 h-3.5" /> : <Minus className="w-3.5 h-3.5" />}
            <span>{isPositive ? '+' : ''}{delta}%</span>
            {deltaText && <span className="text-gray-400 font-normal">({deltaText})</span>}
          </div>
        )}
        {subtext && <span className="text-gray-400 text-xs font-normal ml-auto">{subtext}</span>}
      </div>
    </motion.div>
  );
};
