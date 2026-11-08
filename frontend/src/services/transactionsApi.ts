import { apiClient } from './api';
import {
  Transaction,
  Category,
  TransactionFilterParams,
  TransactionCreatePayload,
} from '../types/transaction';

export const transactionsApi = {
  listTransactions: async (params?: TransactionFilterParams): Promise<Transaction[]> => {
    const response = await apiClient.get<Transaction[]>('/transactions', { params });
    return response.data;
  },

  createTransaction: async (data: TransactionCreatePayload): Promise<Transaction> => {
    const response = await apiClient.post<Transaction>('/transactions', data);
    return response.data;
  },

  listCategories: async (): Promise<Category[]> => {
    const response = await apiClient.get<Category[]>('/transactions/categories');
    return response.data;
  },
};

