export interface Category {
  id: string;
  name: string;
  transaction_type: 'expense' | 'income';
}

export interface Transaction {
  id: string;
  user_id: string;
  amount: number | string;
  currency: string;
  transaction_type: 'expense' | 'income';
  status: string;
  merchant_name?: string | null;
  category_id?: string | null;
  category?: Category | null;
  paypal_order_id?: string | null;
  paypal_capture_id?: string | null;
  transaction_date: string;
  created_at: string;
  updated_at: string;
}

export interface TransactionFilterParams {
  start_date?: string;
  end_date?: string;
  category_id?: string;
  transaction_type?: 'expense' | 'income';
  currency?: string;
  status?: string;
  limit?: number;
  offset?: number;
}

export interface TransactionCreatePayload {
  amount: number;
  currency?: string;
  transaction_type?: 'expense' | 'income';
  status?: string;
  merchant_name?: string;
  category_id?: string;
  transaction_date?: string;
  paypal_order_id?: string;
  paypal_capture_id?: string;
}

