import React from 'react';
import { PaypalCheckoutCard } from '../components/payments/PaypalCheckoutCard';
import { ShieldCheck, Info, Check, RefreshCw } from 'lucide-react';

export const CheckoutPage: React.FC = () => {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-[#0F172A]">
          PayPal Developer Sandbox Simulator
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Simulate online purchases using PayPal Orders v2 API with backend idempotency and verification.
        </p>
      </div>

      {/* Main Checkout Card */}
      <PaypalCheckoutCard />

      {/* Developer Sandbox Integration Info Card */}
      <div className="max-w-2xl mx-auto bg-white border border-slate-200/80 rounded-xl p-5 shadow-2xs space-y-4">
        <div className="flex items-center gap-2 text-xs font-semibold text-[#0F766E] uppercase tracking-wider">
          <Info className="w-4 h-4" />
          <span>How FinTracker Integrates with PayPal</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-600">
          <div className="p-3 bg-[#F8FAFC] rounded-lg border border-slate-200/60 space-y-1">
            <span className="font-bold text-[#0F172A] block">1. Orders API v2</span>
            <p className="text-[11px] text-slate-500">
              Orders are generated on the server with strict schema validation and approval intent.
            </p>
          </div>

          <div className="p-3 bg-[#F8FAFC] rounded-lg border border-slate-200/60 space-y-1">
            <span className="font-bold text-[#0F172A] block">2. Approval & Sandbox</span>
            <p className="text-[11px] text-slate-500">
              Customers approve in PayPal's official sandbox portal without exposing card data.
            </p>
          </div>

          <div className="p-3 bg-[#F8FAFC] rounded-lg border border-slate-200/60 space-y-1">
            <span className="font-bold text-[#0F172A] block">3. Backend Capture</span>
            <p className="text-[11px] text-slate-500">
              Deterministic capture guarantees local records match authorized amounts idempotently.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

