import React from 'react';

interface BadgeProps {
  variant?: 'green' | 'yellow' | 'red' | 'purple' | 'blue';
  children: React.ReactNode;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({ variant = 'purple', children, className = '' }) => {
  const variantStyles = {
    green: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    yellow: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    red: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
    purple: 'bg-indigo-500/15 text-indigo-400 border-indigo-500/30',
    blue: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider border ${variantStyles[variant]} ${className}`}>
      {children}
    </span>
  );
};
