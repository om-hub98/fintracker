import React, { useState, useEffect } from 'react';
import { Card } from '../common/Card';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { Button } from '../common/Button';
import { paymentsApi } from '../../services/paymentsApi';
import { transactionsApi } from '../../services/transactionsApi';
import { Category } from '../../types/transaction';
import { OrderCreateResponse, OrderCaptureResponse } from '../../types/payment';
import { ShieldCheck, ExternalLink, CheckCircle2, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const PaypalCheckoutCard: React.FC = () => {
  const navigate = useNavigate();
  const [categories, setCategories] = useState<Category[]>([]);
  const [amount, setAmount] = useState('49.99');
  const [currency, setCurrency] = useState('USD');
  const [merchantName, setMerchantName] = useState('GitHub Subscriptions');
  const [categoryId, setCategoryId] = useState('');
  const [description, setDescription] = useState('Developer Tools Monthly Seat');

  const [isCreatingOrder, setIsCreatingOrder] = useState(false);
  const [isCapturingOrder, setIsCapturingOrder] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [createdOrder, setCreatedOrder] = useState<OrderCreateResponse | null>(null);
  const [capturedReceipt, setCapturedReceipt] = useState<OrderCaptureResponse | null>(null);

  useEffect(() => {
    transactionsApi
      .listCategories()
      .then((cats) => {
        const expenseCats = cats.filter((c) => c.transaction_type === 'expense');
        setCategories(expenseCats);
        if (expenseCats.length > 0) setCategoryId(expenseCats[0].id);
      })
      .catch((err) => console.error('Failed to load categories:', err));
  }, []);

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    const numAmount = parseFloat(amount);
    if (!numAmount || numAmount <= 0) {
      setError('Please specify a positive monetary amount.');
      return;
    }

    setIsCreatingOrder(true);
    setError(null);
    setCapturedReceipt(null);

    try {
      const order = await paymentsApi.createOrder({
        amount: numAmount,
        currency,
        merchant_name: merchantName.trim() || 'PayPal Sandbox Merchant',
        category_id: categoryId || undefined,
        description: description.trim() || undefined,
      });
      setCreatedOrder(order);
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to create PayPal Sandbox order.');
    } finally {
      setIsCreatingOrder(false);
    }
  };

  const handleCaptureOrder = async () => {
    if (!createdOrder) return;

    setIsCapturingOrder(true);
    setError(null);

    try {
      const captureResult = await paymentsApi.captureOrder(createdOrder.order_id);
      setCapturedReceipt(captureResult);
      // Dispatch event so Dashboard and Transactions ledger update immediately
      window.dispatchEvent(new Event('transaction_created'));
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
        'Order capture failed. Ensure the order was approved or verify sandbox credentials.'
      );
    } finally {
      setIsCapturingOrder(false);
    }
  };

  const handleResetFlow = () => {
    setCreatedOrder(null);
    setCapturedReceipt(null);
    setError(null);
  };

  return (
    <Card className="max-w-2xl mx-auto shadow-md">
      {/* Header */}
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-[#0F766E] to-[#14B8A6] text-white flex items-center justify-center shadow-2xs">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-[#0F172A]">PayPal Sandbox Checkout</h3>
            <p className="text-xs text-slate-500">
              Interactive test payment flow with deterministic capture & duplicate prevention
            </p>
          </div>
        </div>
        <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-teal-50 text-[#0F766E] border border-teal-100">
          Sandbox v2
        </span>
      </div>

      {error && (
        <div className="mt-4 p-3.5 text-xs rounded-xl bg-red-50 text-[#DC2626] border border-red-200">
          {error}
        </div>
      )}

      {/* State 1: Order Creation Form */}
      {!createdOrder && (
        <form onSubmit={handleCreateOrder} className="mt-5 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <div className="col-span-2">
              <Input
                label="Amount"
                type="number"
                step="0.01"
                min="0.01"
                required
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                placeholder="0.00"
              />
            </div>
            <div>
              <Select
                label="Currency"
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
                options={[
                  { value: 'USD', label: 'USD ($)' },
                  { value: 'EUR', label: 'EUR (€)' },
                  { value: 'GBP', label: 'GBP (£)' },
                ]}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <Input
              label="Merchant Name"
              value={merchantName}
              onChange={(e) => setMerchantName(e.target.value)}
              placeholder="e.g. Acme Corp, AWS, Spotify"
            />
            <Select
              label="Budget Category"
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              options={categories.map((c) => ({
                value: c.id,
                label: c.name,
              }))}
            />
          </div>

          <Input
            label="Order Description / Memo"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="What is this purchase for?"
          />

          <div className="pt-2">
            <Button
              type="submit"
              variant="primary"
              size="md"
              className="w-full"
              isLoading={isCreatingOrder}
            >
              Generate PayPal Sandbox Order
            </Button>
          </div>
        </form>
      )}

      {/* State 2: Order Created, Awaiting Approval & Capture */}
      {createdOrder && !capturedReceipt && (
        <div className="mt-5 space-y-5 animate-in fade-in">
          <div className="p-4 rounded-xl bg-[#F8FAFC] border border-slate-200/80 space-y-3">
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-500 font-medium">Order Status:</span>
              <span className="font-semibold text-[#2563EB] bg-blue-50 px-2 py-0.5 rounded-full border border-blue-100">
                {createdOrder.status}
              </span>
            </div>
            <div className="text-xs">
              <span className="text-slate-400 block text-[10px] uppercase font-semibold">PayPal Order ID:</span>
              <span className="font-mono font-semibold text-[#0F172A] break-all">
                {createdOrder.order_id}
              </span>
            </div>
          </div>

          {/* Action options */}
          <div className="space-y-3">
            {createdOrder.approval_url && (
              <a
                href={createdOrder.approval_url}
                target="_blank"
                rel="noopener noreferrer"
                className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 text-xs sm:text-sm font-semibold rounded-lg bg-[#0F766E] hover:bg-[#115E59] text-white transition-all shadow-xs"
              >
                <span>Authorize in PayPal Sandbox UI</span>
                <ExternalLink className="w-4 h-4" />
              </a>
            )}

            <Button
              variant="accent"
              size="md"
              className="w-full"
              onClick={handleCaptureOrder}
              isLoading={isCapturingOrder}
            >
              Capture & Finalize Payment Record
            </Button>

            <button
              onClick={handleResetFlow}
              className="w-full text-center text-xs text-slate-400 hover:text-slate-600 transition-colors pt-2"
            >
              ← Cancel & start new order
            </button>
          </div>
        </div>
      )}

      {/* State 3: Capture Succeeded / Receipt Card */}
      {capturedReceipt && (
        <div className="mt-5 space-y-5 animate-in zoom-in-95">
          <div className="p-5 rounded-xl bg-emerald-50/70 border border-emerald-200 text-center space-y-2">
            <div className="w-12 h-12 rounded-full bg-emerald-100 text-[#16A34A] flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <h4 className="text-base font-bold text-[#0F172A]">Payment Successfully Captured!</h4>
            <p className="text-xs text-slate-600 max-w-sm mx-auto">
              The order was verified and securely recorded in your FinTracker transaction ledger.
            </p>
          </div>

          <div className="bg-[#F8FAFC] border border-slate-200/80 rounded-xl p-4 text-xs font-mono space-y-2.5">
            <div className="flex justify-between border-b border-slate-200/60 pb-2">
              <span className="text-slate-400">Captured Amount:</span>
              <span className="font-bold text-[#0F172A]">
                ${Number(capturedReceipt.amount).toFixed(2)} {capturedReceipt.currency}
              </span>
            </div>
            <div className="flex justify-between border-b border-slate-200/60 pb-2">
              <span className="text-slate-400">Order ID:</span>
              <span className="font-semibold text-slate-700">{capturedReceipt.order_id}</span>
            </div>
            <div className="flex justify-between border-b border-slate-200/60 pb-2">
              <span className="text-slate-400">Capture ID:</span>
              <span className="font-semibold text-[#0F766E]">{capturedReceipt.capture_id}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Ledger Trx ID:</span>
              <span className="font-semibold text-slate-700">{capturedReceipt.transaction_id}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Button
              variant="outline"
              size="md"
              className="flex-1"
              onClick={handleResetFlow}
            >
              Test Another Payment
            </Button>
            <Button
              variant="primary"
              size="md"
              className="flex-1"
              icon={<ArrowRight className="w-4 h-4" />}
              onClick={() => navigate('/transactions')}
            >
              View in Ledger
            </Button>
          </div>
        </div>
      )}
    </Card>
  );
};

