import React, { useState } from 'react';
import { Transaction } from '../../types/transaction';
import { Badge } from '../common/Badge';
import { ArrowUpRight, ArrowDownRight, ShieldCheck, ChevronLeft, ChevronRight, Info } from 'lucide-react';

interface TransactionTableProps {
  transactions: Transaction[];
  isLoading?: boolean;
}

export const TransactionTable: React.FC<TransactionTableProps> = ({
  transactions,
  isLoading = false,
}) => {
  const [selectedPaypalTx, setSelectedPaypalTx] = useState<Transaction | null>(null);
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
              <th className="py-3 px-4">Payment Ref</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4 text-right">Amount</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {isLoading ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-slate-400 animate-pulse">
                  Loading ledger transactions...
                </td>
              </tr>
            ) : paginatedItems.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-slate-400">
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

                    {/* Payment Ref */}
                    <td className="py-3.5 px-4 whitespace-nowrap">
                      {tx.paypal_order_id ? (
                        <button
                          onClick={() => setSelectedPaypalTx(tx)}
                          className="inline-flex items-center gap-1 text-[11px] font-medium text-[#0F766E] bg-teal-50 hover:bg-teal-100 border border-teal-200 px-2 py-0.5 rounded transition-colors"
                        >
                          <ShieldCheck className="w-3 h-3 text-[#14B8A6]" />
                          <span className="font-mono">PayPal</span>
                          <Info className="w-2.5 h-2.5 text-slate-400" />
                        </button>
                      ) : (
                        <span className="text-slate-400 font-mono text-[11px]">Direct Entry</span>
                      )}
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

      {/* PayPal Details Popover Modal */}
      {selectedPaypalTx && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#0F172A]/30 backdrop-blur-xs">
          <div className="bg-white rounded-xl shadow-xl border border-slate-200 p-5 max-w-sm w-full space-y-3">
            <div className="flex items-center gap-2 text-[#0F766E] font-semibold text-sm">
              <ShieldCheck className="w-4 h-4" />
              <span>PayPal Sandbox Reference</span>
            </div>
            <div className="text-xs space-y-2 bg-slate-50 p-3 rounded-lg border border-slate-200/60 font-mono">
              <div>
                <span className="text-slate-400 block text-[10px] uppercase">Order ID:</span>
                <span className="text-[#0F172A] font-semibold break-all">
                  {selectedPaypalTx.paypal_order_id}
                </span>
              </div>
              {selectedPaypalTx.paypal_capture_id && (
                <div>
                  <span className="text-slate-400 block text-[10px] uppercase">Capture ID:</span>
                  <span className="text-[#0F172A] font-semibold break-all">
                    {selectedPaypalTx.paypal_capture_id}
                  </span>
                </div>
              )}
              <div>
                <span className="text-slate-400 block text-[10px] uppercase">Transaction ID:</span>
                <span className="text-slate-600 break-all">{selectedPaypalTx.id}</span>
              </div>
            </div>
            <button
              onClick={() => setSelectedPaypalTx(null)}
              className="w-full text-xs font-semibold py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

