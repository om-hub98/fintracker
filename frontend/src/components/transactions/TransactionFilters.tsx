import React from 'react';
import { Category } from '../../types/transaction';
import { Search, RotateCcw } from 'lucide-react';

interface TransactionFiltersProps {
  categories: Category[];
  search: string;
  onSearchChange: (val: string) => void;
  typeFilter: 'all' | 'expense' | 'income';
  onTypeFilterChange: (val: 'all' | 'expense' | 'income') => void;
  categoryFilter: string;
  onCategoryFilterChange: (val: string) => void;
  currencyFilter: string;
  onCurrencyFilterChange: (val: string) => void;
  onReset: () => void;
}

export const TransactionFilters: React.FC<TransactionFiltersProps> = ({
  categories,
  search,
  onSearchChange,
  typeFilter,
  onTypeFilterChange,
  categoryFilter,
  onCategoryFilterChange,
  currencyFilter,
  onCurrencyFilterChange,
  onReset,
}) => {
  return (
    <div className="bg-white border border-slate-200/80 rounded-xl p-4 shadow-2xs space-y-3">
      <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-3">
        {/* Search Input */}
        <div className="relative flex-1">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 pointer-events-none" />
          <input
            type="text"
            placeholder="Search by merchant, note, or ID..."
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 text-xs bg-[#F8FAFC] border border-slate-200 rounded-lg text-[#0F172A] placeholder:text-slate-400 focus:outline-none focus:border-[#2563EB] focus:ring-1 focus:ring-[#2563EB]"
          />
        </div>

        {/* Type Toggle Pills */}
        <div className="flex items-center bg-slate-100 p-0.5 rounded-lg shrink-0">
          <button
            onClick={() => onTypeFilterChange('all')}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all ${typeFilter === 'all'
                ? 'bg-white text-[#0F172A] shadow-2xs'
                : 'text-slate-600 hover:text-slate-900'
              }`}
          >
            All
          </button>
          <button
            onClick={() => onTypeFilterChange('expense')}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all ${typeFilter === 'expense'
                ? 'bg-white text-[#DC2626] shadow-2xs'
                : 'text-slate-600 hover:text-slate-900'
              }`}
          >
            Expenses
          </button>
          <button
            onClick={() => onTypeFilterChange('income')}
            className={`px-3 py-1 text-xs font-semibold rounded-md transition-all ${typeFilter === 'income'
                ? 'bg-white text-[#16A34A] shadow-2xs'
                : 'text-slate-600 hover:text-slate-900'
              }`}
          >
            Income
          </button>
        </div>

        {/* Category Dropdown */}
        <select
          value={categoryFilter}
          onChange={(e) => onCategoryFilterChange(e.target.value)}
          className="text-xs bg-white border border-slate-200 rounded-lg px-2.5 py-1.5 text-[#0F172A] focus:outline-none focus:border-[#2563EB] cursor-pointer"
        >
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name} ({c.transaction_type})
            </option>
          ))}
        </select>

        {/* Currency Dropdown */}
        <select
          value={currencyFilter}
          onChange={(e) => onCurrencyFilterChange(e.target.value)}
          className="text-xs bg-white border border-slate-200 rounded-lg px-2.5 py-1.5 text-[#0F172A] focus:outline-none focus:border-[#2563EB] cursor-pointer"
        >
          <option value="">All Currencies</option>
          <option value="INR">INR (₹)</option>
          <option value="USD">USD ($)</option>
          <option value="EUR">EUR (€)</option>
          <option value="GBP">GBP (£)</option>
        </select>

        {/* Reset Filter Button */}
        <button
          onClick={onReset}
          className="p-1.5 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-lg transition-colors shrink-0"
          title="Reset filters"
        >
          <RotateCcw className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};

