import { apiClient } from './api';
import {
  OrderCreateRequest,
  OrderCreateResponse,
  OrderCaptureResponse,
} from '../types/payment';

export const paymentsApi = {
  createOrder: async (data: OrderCreateRequest): Promise<OrderCreateResponse> => {
    const response = await apiClient.post<OrderCreateResponse>('/payments/orders', data);
    return response.data;
  },

  captureOrder: async (orderId: string): Promise<OrderCaptureResponse> => {
    const response = await apiClient.post<OrderCaptureResponse>(`/payments/orders/${orderId}/capture`);
    return response.data;
  },
};

