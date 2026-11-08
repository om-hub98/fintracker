import { Transaction } from './transaction';

export interface SpendingSummary {
  start_date?: string | null;
  end_date?: string | null;
  currency: string;
  total_expenses: number | string;
  total_income: number | string;
  transaction_count: number;
}

export interface CategoryBreakdownItem {
  category_id?: string | null;
  category_name: string;
  total_amount: number | string;
  percentage: number;
  transaction_count: number;
}

export interface CategoryBreakdownResponse {
  start_date?: string | null;
  end_date?: string | null;
  currency: string;
  total_expenses: number | string;
  categories: CategoryBreakdownItem[];
}

export type LargestExpensesResponse = Transaction[];

