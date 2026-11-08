export interface OrderCreateRequest {
  amount: number;
  currency?: string;
  description?: string;
  category_id?: string;
  merchant_name?: string;
}

export interface OrderCreateResponse {
  order_id: string;
  status: string;
  approval_url?: string | null;
}

export interface OrderCaptureResponse {
  order_id: string;
  capture_id: string;
  status: string;
  transaction_id: string;
  amount: number | string;
  currency: string;
}

