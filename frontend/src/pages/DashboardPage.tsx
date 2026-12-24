import React, { useState, useEffect, useCallback } from 'react';
import { StatCard } from '../components/dashboard/StatCard';
import { SpendingDonut } from '../components/dashboard/SpendingDonut';
import { RecentTransactionsTable } from '../components/dashboard/RecentTransactionsTable';
import { QuickPromptBanner } from '../components/dashboard/QuickPromptBanner';
import { analyticsApi } from '../services/analyticsApi';
import { transactionsApi } from '../services/transactionsApi';
import { SpendingSummary, CategoryBreakdownResponse } from '../types/analytics';
import { Transaction } from '../types/transaction';
import { DEFAULT_CURRENCY, formatCurrency } from '../utils/currency';
import {
  TrendingUp,
  TrendingDown,
  Wallet,
  Activity,
  RotateCw,
} from 'lucide-react';

export const DashboardPage: React.FC = () => {
  const [summary, setSummary] = useState<SpendingSummary | null>(null);
  const [breakdown, setBreakdown] = useState<CategoryBreakdownResponse | null>(null);
  const [recentTransactions, setRecentTransactions] = useState<Transaction[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchData = useCallback(async () => {
    try {
      const [sumRes, breakRes, txRes] = await Promise.all([
        analyticsApi.getSummary(),
        analyticsApi.getCategoryBreakdown(),
        transactionsApi.listTransactions({ limit: 6 }),
      ]);
      setSummary(sumRes);
      setBreakdown(breakRes);
      setRecentTransactions(txRes);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchData();

    const handleDataChange = () => {
      fetchData();
    };

    window.addEventListener('user_id_changed', handleDataChange);
    window.addEventListener('transaction_created', handleDataChange);
    return () => {
      window.removeEventListener('user_id_changed', handleDataChange);
      window.removeEventListener('transaction_created', handleDataChange);
    };
  }, [fetchData]);

  const handleManualRefresh = () => {
    setIsRefreshing(true);
    fetchData();
  };

  const totalIncomeNum = summary ? Number(summary.total_income) : 0;
  const totalExpenseNum = summary ? Number(summary.total_expenses) : 0;
  const netBalanceNum = totalIncomeNum - totalExpenseNum;
  const activeCurrency = summary?.currency || DEFAULT_CURRENCY;

  const formatAmount = (val: number) => formatCurrency(val, activeCurrency);

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#0F172A]">
            Financial Overview
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Real-time ledger summary and deterministic spending analytics.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-medium text-slate-500 bg-white border border-slate-200/80 px-3 py-1.5 rounded-lg shadow-2xs">
            📅 All-Time Activity
          </span>
          <button
            onClick={handleManualRefresh}
            disabled={isRefreshing}
            className="p-1.5 text-slate-500 hover:text-slate-700 bg-white border border-slate-200/80 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors disabled:opacity-50"
            title="Refresh data"
            aria-label="Refresh data"
          >
            <RotateCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin text-[#2563EB]' : ''}`} />
          </button>
        </div>
      </div>

      {/* KPI Stat Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Income"
          amount={isLoading ? '...' : formatAmount(totalIncomeNum)}
          subtitle="Salary & inflows recorded"
          variant="positive"
          icon={<TrendingUp className="w-4 h-4" />}
          badge={
            <span className="text-[11px] font-semibold text-[#16A34A] bg-emerald-50 px-2 py-0.5 rounded-full">
              Inflows
            </span>
          }
        />

        <StatCard
          title="Total Expenses"
          amount={isLoading ? '...' : formatAmount(totalExpenseNum)}
          subtitle="Purchases & subscriptions"
          variant="negative"
          icon={<TrendingDown className="w-4 h-4" />}
          badge={
            <span className="text-[11px] font-semibold text-[#DC2626] bg-red-50 px-2 py-0.5 rounded-full">
              Outflows
            </span>
          }
        />

        <StatCard
          title="Net Cashflow"
          amount={isLoading ? '...' : `${netBalanceNum >= 0 ? '+' : ''}${formatAmount(netBalanceNum)}`}
          subtitle={netBalanceNum >= 0 ? 'Surplus balance' : 'Deficit balance'}
          variant={netBalanceNum >= 0 ? 'primary' : 'negative'}
          icon={<Wallet className="w-4 h-4" />}
          badge={
            <span className={`text-[11px] font-semibold px-2 py-0.5 rounded-full ${netBalanceNum >= 0 ? 'text-[#2563EB] bg-blue-50' : 'text-[#DC2626] bg-red-50'
              }`}>
              {netBalanceNum >= 0 ? 'Healthy' : 'Deficit'}
            </span>
          }
        />

        <StatCard
          title="Transactions"
          amount={isLoading ? '...' : String(summary?.transaction_count || 0)}
          subtitle={
            summary && summary.transaction_count > 0
              ? `Avg ticket ${formatAmount(totalExpenseNum / (summary.transaction_count || 1))}`
              : 'Ledger entries'
          }
          variant="secondary"
          icon={<Activity className="w-4 h-4" />}
          badge={
            <span className="text-[11px] font-semibold text-[#0F766E] bg-teal-50 px-2 py-0.5 rounded-full">
              Verified
            </span>
          }
        />
      </div>

      {/* Visual Charts & Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <SpendingDonut
          categories={breakdown?.categories || []}
          totalExpenses={breakdown?.total_expenses || 0}
          currency={breakdown?.currency || DEFAULT_CURRENCY}
          isLoading={isLoading}
        />

        <RecentTransactionsTable
          transactions={recentTransactions}
          isLoading={isLoading}
        />
      </div>

      {/* Quick AI Prompt Launcher */}
      <QuickPromptBanner />
    </div>
  );
};

