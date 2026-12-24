import React from 'react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts';
import { Card } from '../common/Card';
import { CategoryBreakdownItem } from '../../types/analytics';
import { DEFAULT_CURRENCY, formatCurrency } from '../../utils/currency';

interface SpendingDonutProps {
  categories: CategoryBreakdownItem[];
  totalExpenses: number | string;
  currency?: string;
  isLoading?: boolean;
}

const PALETTE = [
  '#2563EB', // Primary Blue
  '#0F766E', // Secondary Deep Teal
  '#14B8A6', // Accent Teal
  '#3B82F6', // Blue 500
  '#0D9488', // Teal 600
  '#6366F1', // Indigo 500
  '#8B5CF6', // Purple 500
];

export const SpendingDonut: React.FC<SpendingDonutProps> = ({
  categories,
  totalExpenses,
  currency = DEFAULT_CURRENCY,
  isLoading = false,
}) => {
  const chartData = categories.map((cat) => ({
    name: cat.category_name,
    value: Number(cat.total_amount),
    percentage: cat.percentage,
    count: cat.transaction_count,
  }));

  const formattedTotal = formatCurrency(totalExpenses, currency);

  return (
    <Card className="h-full flex flex-col justify-between">
      <div className="flex items-center justify-between pb-3 border-b border-slate-100">
        <div>
          <h3 className="text-sm font-semibold text-[#0F172A]">Spending by Category</h3>
          <p className="text-xs text-slate-500">Distribution across active expense groups</p>
        </div>
        <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full">
          {categories.length} {categories.length === 1 ? 'Category' : 'Categories'}
        </span>
      </div>

      {isLoading ? (
        <div className="h-64 flex items-center justify-center">
          <div className="animate-pulse text-xs text-slate-400">Loading breakdown...</div>
        </div>
      ) : chartData.length === 0 ? (
        <div className="h-64 flex flex-col items-center justify-center text-center p-4">
          <p className="text-sm font-medium text-slate-600">No expenses recorded yet</p>
          <p className="text-xs text-slate-400 mt-1 max-w-xs">
            Transactions will automatically group into spending categories here.
          </p>
        </div>
      ) : (
        <div className="py-4 flex-1 flex flex-col">
          <div className="relative h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-[#0F172A] text-white text-xs rounded-lg py-1.5 px-3 shadow-lg">
                          <p className="font-semibold">{data.name}</p>
                          <p className="text-slate-300">
                            {formatCurrency(data.value, currency)} ({data.percentage}%)
                          </p>
                          <p className="text-slate-400 text-[10px]">
                            {data.count} {data.count === 1 ? 'purchase' : 'purchases'}
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Pie
                  data={chartData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={85}
                  paddingAngle={3}
                  dataKey="value"
                >
                  {chartData.map((_, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={PALETTE[index % PALETTE.length]}
                      stroke="#FFFFFF"
                      strokeWidth={2}
                    />
                  ))}
                </Pie>
              </PieChart>
            </ResponsiveContainer>

            {/* Centered Total Label */}
            <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
              <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
                Total Spent
              </span>
              <span className="text-sm font-bold text-[#0F172A] tabular-numbers">
                {formattedTotal}
              </span>
            </div>
          </div>

          {/* Category Legend list */}
          <div className="mt-4 grid grid-cols-2 gap-2 max-h-36 overflow-y-auto pr-1">
            {chartData.map((item, idx) => (
              <div key={item.name} className="flex items-center gap-2 text-xs">
                <span
                  className="w-2.5 h-2.5 rounded-full shrink-0"
                  style={{ backgroundColor: PALETTE[idx % PALETTE.length] }}
                />
                <span className="truncate text-slate-700 font-medium">{item.name}</span>
                <span className="ml-auto text-slate-400 tabular-numbers font-mono text-[11px]">
                  {item.percentage}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
};

