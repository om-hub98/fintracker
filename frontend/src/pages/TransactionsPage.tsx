import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { TransactionTable } from '../components/transactions/TransactionTable';
import { TransactionFilters } from '../components/transactions/TransactionFilters';
import { transactionsApi } from '../services/transactionsApi';
import { Transaction, Category } from '../types/transaction';
import { Receipt, RefreshCw } from 'lucide-react';

export const TransactionsPage: React.FC = () => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Filter states
  const [search, setSearch] = useState('');
  const [typeFilter, setTypeFilter] = useState<'all' | 'expense' | 'income'>('all');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [currencyFilter, setCurrencyFilter] = useState('');

  const loadData = useCallback(async () => {
    try {
      const [txData, catData] = await Promise.all([
        transactionsApi.listTransactions({
          transaction_type: typeFilter !== 'all' ? typeFilter : undefined,
          category_id: categoryFilter || undefined,
          currency: currencyFilter || undefined,
          limit: 150,
        }),
        transactionsApi.listCategories(),
      ]);
      setTransactions(txData);
      setCategories(catData);
    } catch (err) {
      console.error('Error fetching transactions:', err);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, [typeFilter, categoryFilter, currencyFilter]);

  useEffect(() => {
    loadData();

    const handleDataChange = () => {
      loadData();
    };

    window.addEventListener('user_id_changed', handleDataChange);
    window.addEventListener('transaction_created', handleDataChange);
    return () => {
      window.removeEventListener('user_id_changed', handleDataChange);
      window.removeEventListener('transaction_created', handleDataChange);
    };
  }, [loadData]);

  const handleResetFilters = () => {
    setSearch('');
    setTypeFilter('all');
    setCategoryFilter('');
    setCurrencyFilter('');
  };

  // Client-side text search over merchant, id, notes
  const filteredTransactions = useMemo(() => {
    if (!search.trim()) return transactions;
    const q = search.toLowerCase();
    return transactions.filter(
      (tx) =>
        tx.merchant_name?.toLowerCase().includes(q) ||
        tx.category?.name.toLowerCase().includes(q) ||
        tx.paypal_order_id?.toLowerCase().includes(q) ||
        tx.id.toLowerCase().includes(q)
    );
  }, [transactions, search]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold tracking-tight text-[#0F172A]">
              Transactions Ledger
            </h1>
            <span className="text-xs bg-slate-100 font-semibold text-slate-600 px-2.5 py-0.5 rounded-full">
              {filteredTransactions.length} records
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Complete history of verified financial transactions and PayPal sandbox checkouts.
          </p>
        </div>

        <button
          onClick={() => {
            setIsRefreshing(true);
            loadData();
          }}
          disabled={isRefreshing}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold text-slate-600 bg-white border border-slate-200/80 rounded-lg shadow-2xs hover:bg-slate-50 transition-colors self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-[#2563EB]' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Filters Toolbar */}
      <TransactionFilters
        categories={categories}
        search={search}
        onSearchChange={setSearch}
        typeFilter={typeFilter}
        onTypeFilterChange={setTypeFilter}
        categoryFilter={categoryFilter}
        onCategoryFilterChange={setCategoryFilter}
        currencyFilter={currencyFilter}
        onCurrencyFilterChange={setCurrencyFilter}
        onReset={handleResetFilters}
      />

      {/* Table */}
      <TransactionTable
        transactions={filteredTransactions}
        isLoading={isLoading}
      />
    </div>
  );
};

