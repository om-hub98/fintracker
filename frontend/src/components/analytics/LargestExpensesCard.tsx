import React from 'react';
import { Card } from '../common/Card';
import { Badge } from '../common/Badge';
import { Transaction } from '../../types/transaction';
import { Award, ShieldCheck } from 'lucide-react';

interface LargestExpensesCardProps {
  expenses: Transaction[];
  isLoading?: boolean;
}

export const LargestExpensesCard: React.FC<LargestExpensesCardProps> = ({
  expenses,
  isLoading = false,
}) => {
  return (
    <Card className="h-full">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-blue-50 text-[#2563EB] flex items-center justify-center">
            <Award className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-[#0F172A]">Largest Expenses Leaderboard</h3>
            <p className="text-xs text-slate-500">Highest individual purchases and debits</p>
          </div>
        </div>
        <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full">
          Top {expenses.length}
        </span>
      </div>

      {isLoading ? (
        <div className="py-12 text-center text-xs text-slate-400 animate-pulse">
          Retrieving highest expense transactions...
        </div>
      ) : expenses.length === 0 ? (
        <div className="py-12 text-center text-xs text-slate-400">
          No expense transactions recorded yet.
        </div>
      ) : (
        <div className="divide-y divide-slate-100 pt-2">
          {expenses.map((tx, index) => {
            const formattedDate = new Date(tx.transaction_date || tx.created_at).toLocaleDateString('en-US', {
              month: 'short',
              day: 'numeric',
              year: 'numeric',
            });

            const formattedAmount = new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency: tx.currency || 'USD',
            }).format(Number(tx.amount));

            return (
              <div key={tx.id} className="py-3 flex items-center justify-between gap-3 hover:bg-slate-50/60 px-2 rounded-lg transition-colors">
                {/* Rank & Merchant */}
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className={`w-6 h-6 rounded-full flex items-center justify-center font-bold text-xs shrink-0 ${index === 0
                        ? 'bg-amber-100 text-amber-800'
                        : index === 1
                          ? 'bg-slate-200 text-slate-700'
                          : index === 2
                            ? 'bg-orange-100 text-orange-800'
                            : 'bg-slate-100 text-slate-500'
                      }`}
                  >
                    #{index + 1}
                  </span>

                  <div className="min-w-0">
                    <p className="font-semibold text-xs text-[#0F172A] truncate">
                      {tx.merchant_name || 'Purchase'}
                    </p>
                    <div className="flex items-center gap-2 mt-0.5 text-[11px] text-slate-400">
                      <span>{formattedDate}</span>
                      {tx.paypal_order_id && (
                        <span className="inline-flex items-center gap-0.5 text-[#0F766E] font-medium">
                          <ShieldCheck className="w-2.5 h-2.5" /> PayPal
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Amount & Category Badge */}
                <div className="text-right shrink-0">
                  <span className="font-bold text-sm text-[#0F172A] tabular-numbers block">
                    {formattedAmount}
                  </span>
                  <div className="mt-0.5">
                    {tx.category ? (
                      <Badge size="sm" variant="secondary">
                        {tx.category.name}
                      </Badge>
                    ) : (
                      <span className="text-[10px] text-slate-400">General</span>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
};

