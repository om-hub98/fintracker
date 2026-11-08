import { apiClient } from './api';
import {
  SpendingSummary,
  CategoryBreakdownResponse,
  LargestExpensesResponse,
} from '../types/analytics';

export interface AnalyticsFilterParams {
  start_date?: string;
  end_date?: string;
  currency?: string;
}

export const analyticsApi = {
  getSummary: async (params?: AnalyticsFilterParams): Promise<SpendingSummary> => {
    const response = await apiClient.get<SpendingSummary>('/analytics/summary', { params });
    return response.data;
  },

  getCategoryBreakdown: async (params?: AnalyticsFilterParams): Promise<CategoryBreakdownResponse> => {
    const response = await apiClient.get<CategoryBreakdownResponse>('/analytics/categories', { params });
    return response.data;
  },

  getLargestExpenses: async (params?: AnalyticsFilterParams & { limit?: number }): Promise<LargestExpensesResponse> => {
    const response = await apiClient.get<LargestExpensesResponse>('/analytics/largest', { params });
    return response.data;
  },
};

