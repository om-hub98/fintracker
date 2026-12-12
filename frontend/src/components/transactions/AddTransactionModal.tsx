import React, { useState, useEffect } from 'react';
import { Modal } from '../common/Modal';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { Button } from '../common/Button';
import { transactionsApi } from '../../services/transactionsApi';
import { Category } from '../../types/transaction';
import { DEFAULT_CURRENCY } from '../../utils/currency';

interface AddTransactionModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: () => void;
}

export const AddTransactionModal: React.FC<AddTransactionModalProps> = ({
  isOpen,
  onClose,
  onSuccess,
}) => {
  const [categories, setCategories] = useState<Category[]>([]);
  const [amount, setAmount] = useState('');
  const [currency, setCurrency] = useState(DEFAULT_CURRENCY);
  const [type, setType] = useState<'expense' | 'income'>('expense');
  const [categoryId, setCategoryId] = useState('');
  const [merchantName, setMerchantName] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      transactionsApi
        .listCategories()
        .then((cats) => {
          setCategories(cats);
          if (cats.length > 0 && !categoryId) {
            setCategoryId(cats[0].id);
          }
        })
        .catch((err) => console.error('Error fetching categories:', err));
    }
  }, [isOpen]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const numAmount = parseFloat(amount);
    if (!numAmount || numAmount <= 0) {
      setError('Please enter a valid amount greater than 0.');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      await transactionsApi.createTransaction({
        amount: numAmount,
        currency,
        transaction_type: type,
        category_id: categoryId || undefined,
        merchant_name: merchantName.trim() || undefined,
        transaction_date: date ? new Date(date).toISOString() : undefined,
        status: 'COMPLETED',
      });

      // Reset form
      setAmount('');
      setMerchantName('');
      onClose();
      if (onSuccess) onSuccess();
      // Dispatch custom event to notify all components to refresh data
      window.dispatchEvent(new Event('transaction_created'));
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to record transaction. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const filteredCategories = categories.filter((c) => c.transaction_type === type);

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Record New Transaction"
      description="Manually record an expense or income entry into your ledger."
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="p-3 text-xs rounded-lg bg-red-50 text-[#DC2626] border border-red-200">
            {error}
          </div>
        )}

        {/* Transaction Type Segmented Toggle */}
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider">
            Transaction Type
          </label>
          <div className="grid grid-cols-2 gap-2 bg-slate-100 p-1 rounded-xl">
            <button
              type="button"
              onClick={() => {
                setType('expense');
                const firstExp = categories.find((c) => c.transaction_type === 'expense');
                if (firstExp) setCategoryId(firstExp.id);
              }}
              className={`py-1.5 text-xs font-semibold rounded-lg transition-all ${type === 'expense'
                  ? 'bg-white text-[#DC2626] shadow-2xs'
                  : 'text-slate-600 hover:text-slate-900'
                }`}
            >
              Expense (-)
            </button>
            <button
              type="button"
              onClick={() => {
                setType('income');
                const firstInc = categories.find((c) => c.transaction_type === 'income');
                if (firstInc) setCategoryId(firstInc.id);
              }}
              className={`py-1.5 text-xs font-semibold rounded-lg transition-all ${type === 'income'
                  ? 'bg-white text-[#16A34A] shadow-2xs'
                  : 'text-slate-600 hover:text-slate-900'
                }`}
            >
              Income (+)
            </button>
          </div>
        </div>

        {/* Amount & Currency */}
        <div className="grid grid-cols-3 gap-3">
          <div className="col-span-2">
            <Input
              label="Amount"
              type="number"
              step="0.01"
              min="0.01"
              required
              placeholder="0.00"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
            />
          </div>
          <div>
            <Select
              label="Currency"
              value={currency}
              onChange={(e) => setCurrency(e.target.value)}
              options={[
                { value: 'INR', label: 'INR (₹)' },
                { value: 'USD', label: 'USD ($)' },
                { value: 'EUR', label: 'EUR (€)' },
                { value: 'GBP', label: 'GBP (£)' },
              ]}
            />
          </div>
        </div>

        {/* Category */}
        <Select
          label="Category"
          value={categoryId}
          onChange={(e) => setCategoryId(e.target.value)}
          options={filteredCategories.map((c) => ({
            value: c.id,
            label: c.name,
          }))}
        />

        {/* Merchant / Description */}
        <Input
          label="Merchant or Description"
          placeholder="e.g. Whole Foods, Netflix, Client Retainer"
          value={merchantName}
          onChange={(e) => setMerchantName(e.target.value)}
        />

        {/* Date */}
        <Input
          label="Transaction Date"
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />

        {/* Actions */}
        <div className="flex items-center justify-end gap-2 pt-3 border-t border-slate-100">
          <Button type="button" variant="outline" size="sm" onClick={onClose} disabled={isLoading}>
            Cancel
          </Button>
          <Button
            type="submit"
            variant="primary"
            size="sm"
            isLoading={isLoading}
          >
            Save Transaction
          </Button>
        </div>
      </form>
    </Modal>
  );
};

