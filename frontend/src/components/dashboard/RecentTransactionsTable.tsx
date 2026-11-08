import React from 'react';
import { Link } from 'react-router-dom';
import { Card } from '../common/Card';
import { Badge } from '../common/Badge';
import { Transaction } from '../../types/transaction';
import { ArrowUpRight, ArrowDownRight, ArrowRight, ShieldCheck } from 'lucide-react';

interface RecentTransactionsTableProps {
  transactions: Transaction[];
  isLoading?: boolean;
}

export const RecentTransactionsTable: React.FC<RecentTransactionsTableProps> = ({
  transactions,
  isLoading = false,
}) => {
  return (
    <Card className="h-full flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div>
            <h3 className="text-sm font-semibold text-[#0F172A]">Recent Transactions</h3>
            <p className="text-xs text-slate-500">Latest recorded income and expenses</p>
          </div>
          <Link
            to="/transactions"
            className="text-xs font-semibold text-[#2563EB] hover:text-[#1D4ED8] flex items-center gap-1 transition-colors"
          >
            <span>View all</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {isLoading ? (
          <div className="py-12 text-center text-xs text-slate-400 animate-pulse">
            Loading recent transactions...
          </div>
        ) : transactions.length === 0 ? (
          <div className="py-12 text-center text-xs text-slate-400">
            No transactions found for this user.
          </div>
        ) : (
          <div className="divide-y divide-slate-100 overflow-x-auto">
            {transactions.slice(0, 6).map((tx) => {
              const isIncome = tx.transaction_type === 'income';
              const formattedDate = new Date(tx.transaction_date || tx.created_at).toLocaleDateString('en-US', {
                month: 'short',
                day: 'numeric',
              });

              const formattedAmount = new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: tx.currency || 'USD',
              }).format(Number(tx.amount));

              return (
                <div key={tx.id} className="py-3 flex items-center justify-between gap-3 text-xs hover:bg-slate-50/60 px-1 rounded-lg transition-colors">
                  {/* Icon & Details */}
                  <div className="flex items-center gap-3 min-w-0">
                    <div
                      className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 ${isIncome ? 'bg-emerald-50 text-[#16A34A]' : 'bg-red-50 text-[#DC2626]'
                        }`}
                    >
                      {isIncome ? (
                        <ArrowUpRight className="w-4 h-4" />
                      ) : (
                        <ArrowDownRight className="w-4 h-4" />
                      )}
                    </div>
                    <div className="min-w-0">
                      <p className="font-medium text-[#0F172A] truncate">
                        {tx.merchant_name || (isIncome ? 'Income Source' : 'General Purchase')}
                      </p>
                      <div className="flex items-center gap-1.5 mt-0.5">
                        <span className="text-[11px] text-slate-400">{formattedDate}</span>
                        {tx.paypal_order_id && (
                          <span className="inline-flex items-center gap-0.5 text-[10px] text-[#0F766E] bg-teal-50 px-1.5 py-0.2 rounded font-medium">
                            <ShieldCheck className="w-2.5 h-2.5" /> PayPal
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Category & Amount */}
                  <div className="text-right shrink-0">
                    <p
                      className={`font-semibold tabular-numbers text-sm ${isIncome ? 'text-[#16A34A]' : 'text-[#0F172A]'
                        }`}
                    >
                      {isIncome ? `+${formattedAmount}` : `-${formattedAmount}`}
                    </p>
                    <div className="mt-0.5">
                      {tx.category ? (
                        <Badge size="sm" variant={isIncome ? 'positive' : 'secondary'}>
                          {tx.category.name}
                        </Badge>
                      ) : (
                        <span className="text-[10px] text-slate-400">Uncategorized</span>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="pt-3 border-t border-slate-100 mt-2 text-right">
        <span className="text-[11px] text-slate-400">
          Showing up to 6 most recent records
        </span>
      </div>
    </Card>
  );
};

