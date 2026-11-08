import React from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
  prefixIcon?: React.ReactNode;
}

export const Input: React.FC<InputProps> = ({
  label,
  error,
  helperText,
  prefixIcon,
  className = '',
  id,
  ...props
}) => {
  const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, '-') : undefined);

  return (
    <div className="w-full space-y-1.5">
      {label && (
        <label htmlFor={inputId} className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
          {label}
        </label>
      )}
      <div className="relative rounded-lg shadow-2xs">
        {prefixIcon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
            {prefixIcon}
          </div>
        )}
        <input
          id={inputId}
          className={`block w-full rounded-lg border text-sm transition-colors
            ${prefixIcon ? 'pl-9' : 'pl-3.5'} pr-3.5 py-2
            ${error ? 'border-[#DC2626] focus:ring-[#DC2626] focus:border-[#DC2626]' : 'border-slate-200 focus:border-[#2563EB] focus:ring-1 focus:ring-[#2563EB]'}
            bg-white text-[#0F172A] placeholder:text-slate-400 focus:outline-none ${className}`}
          {...props}
        />
      </div>
      {error ? (
        <p className="text-xs text-[#DC2626]">{error}</p>
      ) : helperText ? (
        <p className="text-xs text-slate-500">{helperText}</p>
      ) : null}
    </div>
  );
};

