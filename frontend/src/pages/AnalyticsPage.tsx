import React, { useState, useEffect, useCallback } from 'react';
import { CategoryBreakdownCard } from '../components/analytics/CategoryBreakdownCard';
import { LargestExpensesCard } from '../components/analytics/LargestExpensesCard';
import { analyticsApi } from '../services/analyticsApi';
import { CategoryBreakdownResponse, LargestExpensesResponse, SpendingSummary } from '../types/analytics';
import { RefreshCw, TrendingDown, DollarSign } from 'lucide-react';

export const AnalyticsPage: React.FC = () => {
  const [summary, setSummary] = useState<SpendingSummary | null>(null);
  const [breakdown, setBreakdown] = useState<CategoryBreakdownResponse | null>(null);
  const [largest, setLargest] = useState<LargestExpensesResponse>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const loadAnalytics = useCallback(async () => {
    try {
      const [sumData, breakData, largeData] = await Promise.all([
        analyticsApi.getSummary(),
        analyticsApi.getCategoryBreakdown(),
        analyticsApi.getLargestExpenses({ limit: 6 }),
      ]);
      setSummary(sumData);
      setBreakdown(breakData);
      setLargest(largeData);
    } catch (err) {
      console.error('Error fetching analytics data:', err);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadAnalytics();

    const handleDataChange = () => {
      loadAnalytics();
    };

    window.addEventListener('user_id_changed', handleDataChange);
    window.addEventListener('transaction_created', handleDataChange);
    return () => {
      window.removeEventListener('user_id_changed', handleDataChange);
      window.removeEventListener('transaction_created', handleDataChange);
    };
  }, [loadAnalytics]);

  const totalExpenseFormatted = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: summary?.currency || 'USD',
  }).format(Number(summary?.total_expenses || 0));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#0F172A]">
            Spending Analytics
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Algorithmic aggregations, category breakdowns, and top purchase outliers.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => {
              setIsRefreshing(true);
              loadAnalytics();
            }}
            disabled={isRefreshing}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold text-slate-600 bg-white border border-slate-200/80 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-[#2563EB]' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Analytics Summary Banner */}
      <div className="bg-white border border-slate-200/80 rounded-xl p-5 shadow-2xs flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-red-50 text-[#DC2626] flex items-center justify-center shrink-0">
            <TrendingDown className="w-5 h-5" />
          </div>
          <div>
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">
              Aggregate Outflow
            </span>
            <div className="flex items-baseline gap-2">
              <span className="text-xl font-bold text-[#0F172A] tabular-numbers">
                {isLoading ? '...' : totalExpenseFormatted}
              </span>
              <span className="text-xs text-slate-500">
                across {summary?.transaction_count || 0} total events
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-6 text-xs text-slate-600 border-t md:border-t-0 md:border-l border-slate-100 pt-3 md:pt-0 md:pl-6">
          <div>
            <span className="text-[10px] uppercase font-semibold text-slate-400 block">Unique Categories</span>
            <span className="text-base font-bold text-[#0F766E]">{breakdown?.categories.length || 0}</span>
          </div>
          <div>
            <span className="text-[10px] uppercase font-semibold text-slate-400 block">Verification Standard</span>
            <span className="text-base font-bold text-[#16A34A] flex items-center gap-1">
              SQL Deterministic
            </span>
          </div>
        </div>
      </div>

      {/* 2-Column Visual Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <CategoryBreakdownCard
          categories={breakdown?.categories || []}
          totalExpenses={breakdown?.total_expenses || 0}
          currency={breakdown?.currency || 'USD'}
          isLoading={isLoading}
        />

        <LargestExpensesCard
          expenses={largest}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
};

