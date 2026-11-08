import React from 'react';

interface BadgeProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'accent' | 'positive' | 'negative' | 'neutral' | 'warning';
  size?: 'sm' | 'md';
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'neutral',
  size = 'md',
  className = '',
}) => {
  const sizeStyles = {
    sm: 'text-[11px] px-2 py-0.5 font-medium',
    md: 'text-xs px-2.5 py-1 font-medium',
  };

  const variantStyles = {
    primary: 'bg-blue-50 text-[#2563EB] border border-blue-100',
    secondary: 'bg-teal-50 text-[#0F766E] border border-teal-100',
    accent: 'bg-teal-50 text-[#0D9488] border border-teal-200',
    positive: 'bg-emerald-50 text-[#16A34A] border border-emerald-100',
    negative: 'bg-red-50 text-[#DC2626] border border-red-100',
    neutral: 'bg-slate-100 text-slate-700 border border-slate-200/60',
    warning: 'bg-amber-50 text-amber-700 border border-amber-200',
  };

  return (
    <span className={`inline-flex items-center rounded-full tracking-wide ${sizeStyles[size]} ${variantStyles[variant]} ${className}`}>
      {children}
    </span>
  );
};

