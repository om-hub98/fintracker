import React, { useState } from 'react';
import { Transaction } from '../../types/transaction';
import { Badge } from '../common/Badge';
import { ArrowUpRight, ArrowDownRight, ChevronLeft, ChevronRight } from 'lucide-react';

interface TransactionTableProps {
  transactions: Transaction[];
  isLoading?: boolean;
}

export const TransactionTable: React.FC<TransactionTableProps> = ({
  transactions,
  isLoading = false,
}) => {
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  const totalPages = Math.ceil(transactions.length / pageSize) || 1;
  const paginatedItems = transactions.slice((currentPage - 1) * pageSize, currentPage * pageSize);

  return (
    <div className="bg-white border border-slate-200/80 rounded-xl shadow-2xs overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-[#F8FAFC] border-b border-slate-200/80 text-slate-500 uppercase tracking-wider font-semibold text-[11px]">
              <th className="py-3 px-4">Date</th>
              <th className="py-3 px-4">Merchant / Notes</th>
              <th className="py-3 px-4">Category</th>
              <th className="py-3 px-4">Type</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4 text-right">Amount</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr>
                <td colSpan={6} className="py-12 text-center text-slate-400 animate-pulse">
                  Loading ledger transactions...
                </td>
              </tr>
            ) : paginatedItems.length === 0 ? (
              <tr>
                <td colSpan={6} className="py-12 text-center text-slate-400">
                  No matching transactions found.
                </td>
              </tr>
            ) : (
              paginatedItems.map((tx) => {
                const isIncome = tx.transaction_type === 'income';
                const formattedDate = new Date(tx.transaction_date || tx.created_at).toLocaleDateString('en-US', {
                  year: 'numeric',
                  month: 'short',
                  day: 'numeric',
                });

                const formattedAmount = new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: tx.currency || 'USD',
                }).format(Number(tx.amount));

                return (
                  <tr key={tx.id} className="hover:bg-slate-50/70 transition-colors">
                    {/* Date */}
                    <td className="py-3.5 px-4 font-mono text-slate-500 whitespace-nowrap">
                      {formattedDate}
                    </td>

                    {/* Merchant */}
                    <td className="py-3.5 px-4 font-medium text-[#0F172A]">
                      <div className="flex items-center gap-2">
                        <span
                          className={`w-6 h-6 rounded-md flex items-center justify-center shrink-0 ${isIncome ? 'bg-emerald-50 text-[#16A34A]' : 'bg-red-50 text-[#DC2626]'
                            }`}
                        >
                          {isIncome ? (
                            <ArrowUpRight className="w-3.5 h-3.5" />
                          ) : (
                            <ArrowDownRight className="w-3.5 h-3.5" />
                          )}
                        </span>
                        <span className="truncate max-w-[200px]">
                          {tx.merchant_name || (isIncome ? 'Income Source' : 'General Purchase')}
                        </span>
                      </div>
                    </td>

                    {/* Category */}
                    <td className="py-3.5 px-4">
                      {tx.category ? (
                        <Badge size="sm" variant={isIncome ? 'positive' : 'secondary'}>
                          {tx.category.name}
                        </Badge>
                      ) : (
                        <span className="text-slate-400">Uncategorized</span>
                      )}
                    </td>

                    {/* Type */}
                    <td className="py-3.5 px-4 capitalize font-medium text-slate-600">
                      {tx.transaction_type}
                    </td>

                    {/* Status */}
                    <td className="py-3.5 px-4">
                      <Badge
                        size="sm"
                        variant={tx.status === 'COMPLETED' ? 'positive' : 'warning'}
                      >
                        {tx.status}
                      </Badge>
                    </td>

                    {/* Amount */}
                    <td className="py-3.5 px-4 text-right font-semibold tabular-numbers text-sm whitespace-nowrap">
                      <span className={isIncome ? 'text-[#16A34A]' : 'text-[#0F172A]'}>
                        {isIncome ? `+${formattedAmount}` : `-${formattedAmount}`}
                      </span>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      <div className="py-3 px-4 bg-[#F8FAFC] border-t border-slate-200/80 flex items-center justify-between text-xs text-slate-500">
        <div>
          Showing{' '}
          <span className="font-semibold text-[#0F172A]">
            {transactions.length === 0 ? 0 : (currentPage - 1) * pageSize + 1}
          </span>{' '}
          to{' '}
          <span className="font-semibold text-[#0F172A]">
            {Math.min(currentPage * pageSize, transactions.length)}
          </span>{' '}
          of <span className="font-semibold text-[#0F172A]">{transactions.length}</span> records
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            disabled={currentPage === 1}
            className="p-1 rounded border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
            title="Previous page"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <span className="text-xs font-medium text-slate-600">
            Page {currentPage} of {totalPages}
          </span>
          <button
            onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
            disabled={currentPage === totalPages}
            className="p-1 rounded border border-slate-200 bg-white hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
            title="Next page"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

