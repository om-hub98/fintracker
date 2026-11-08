import React from 'react';
import { Card } from '../common/Card';
import { CategoryBreakdownItem } from '../../types/analytics';
import { PieChart } from 'lucide-react';

interface CategoryBreakdownCardProps {
  categories: CategoryBreakdownItem[];
  totalExpenses: number | string;
  currency?: string;
  isLoading?: boolean;
}

export const CategoryBreakdownCard: React.FC<CategoryBreakdownCardProps> = ({
  categories,
  totalExpenses,
  currency = 'USD',
  isLoading = false,
}) => {
  const formattedTotal = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
  }).format(Number(totalExpenses));

  return (
    <Card className="h-full">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-teal-50 text-[#0F766E] flex items-center justify-center">
            <PieChart className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-[#0F172A]">Category Breakdown</h3>
            <p className="text-xs text-slate-500">Proportional spend distribution</p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-[10px] uppercase font-semibold text-slate-400 block">Total Expenses</span>
          <span className="text-sm font-bold text-[#DC2626] tabular-numbers">{formattedTotal}</span>
        </div>
      </div>

      {isLoading ? (
        <div className="py-12 text-center text-xs text-slate-400 animate-pulse">
          Calculating category aggregations...
        </div>
      ) : categories.length === 0 ? (
        <div className="py-12 text-center text-xs text-slate-400">
          No expense categories recorded yet.
        </div>
      ) : (
        <div className="divide-y divide-slate-100 pt-3">
          {categories.map((cat) => {
            const formattedCatAmount = new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency,
            }).format(Number(cat.total_amount));

            return (
              <div key={cat.category_name} className="py-3.5 space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-[#0F172A]">{cat.category_name}</span>
                    <span className="text-[11px] text-slate-400 font-medium">
                      ({cat.transaction_count} {cat.transaction_count === 1 ? 'transaction' : 'transactions'})
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-[#0F172A] tabular-numbers">{formattedCatAmount}</span>
                    <span className="font-mono text-[11px] text-[#0F766E] font-semibold bg-teal-50 px-1.5 py-0.5 rounded">
                      {cat.percentage}%
                    </span>
                  </div>
                </div>

                {/* Progress Bar in Accent Color #14B8A6 */}
                <div className="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-[#0F766E] to-[#14B8A6] rounded-full transition-all duration-500"
                    style={{ width: `${Math.min(cat.percentage, 100)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
};

