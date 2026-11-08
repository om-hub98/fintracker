import React from 'react';
import { Card } from '../common/Card';

interface StatCardProps {
  title: string;
  amount: string | number;
  subtitle?: string;
  icon: React.ReactNode;
  variant?: 'primary' | 'positive' | 'negative' | 'secondary' | 'neutral';
  badge?: React.ReactNode;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  amount,
  subtitle,
  icon,
  variant = 'neutral',
  badge,
}) => {
  const iconBgStyles = {
    primary: 'bg-blue-50 text-[#2563EB]',
    positive: 'bg-emerald-50 text-[#16A34A]',
    negative: 'bg-red-50 text-[#DC2626]',
    secondary: 'bg-teal-50 text-[#0F766E]',
    neutral: 'bg-slate-100 text-slate-700',
  };

  const amountColorStyles = {
    primary: 'text-[#0F172A]',
    positive: 'text-[#16A34A]',
    negative: 'text-[#DC2626]',
    secondary: 'text-[#0F766E]',
    neutral: 'text-[#0F172A]',
  };

  return (
    <Card className="hover:border-slate-300/80 transition-all">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
          {title}
        </span>
        <div className={`p-2 rounded-xl ${iconBgStyles[variant]}`}>
          {icon}
        </div>
      </div>

      <div className="mt-3 flex items-baseline justify-between">
        <h4 className={`text-2xl font-bold tracking-tight tabular-numbers ${amountColorStyles[variant]}`}>
          {amount}
        </h4>
        {badge && <div>{badge}</div>}
      </div>

      {subtitle && (
        <p className="mt-1 text-xs text-slate-500 font-medium">
          {subtitle}
        </p>
      )}
    </Card>
  );
};

