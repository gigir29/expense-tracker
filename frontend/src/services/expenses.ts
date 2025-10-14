import api, { handleApiError } from './api';
import type { Category } from './categories';

// Types
export const PaymentMethod = {
  CASH: 'Cash',
  CREDIT_CARD: 'Credit Card',
  DEBIT_CARD: 'Debit Card',
  BANK_TRANSFER: 'Bank Transfer',
  OTHER: 'Other',
} as const;

export type PaymentMethod = typeof PaymentMethod[keyof typeof PaymentMethod];

export interface Expense {
  id: number;
  user_id: number;
  category_id: number;
  amount: number;
  date: string;
  description?: string;
  payment_method: PaymentMethod;
  created_at: string;
  updated_at: string;
  deleted_at?: string;
}

export interface ExpenseWithCategory extends Expense {
  category: Category;
}

export interface ExpenseCreate {
  category_id: number;
  amount: number;
  date: string;
  description?: string;
  payment_method: PaymentMethod;
}

export interface ExpenseUpdate {
  category_id?: number;
  amount?: number;
  date?: string;
  description?: string;
  payment_method?: PaymentMethod;
}

export interface ExpenseListResponse {
  expenses: ExpenseWithCategory[];
  total: number;
  page: number;
  page_size: number;
}

export interface ExpenseSummary {
  total_expenses: number;
  total_amount: number;
  average_amount: number;
  period_start?: string;
  period_end?: string;
}

// Expense Service
class ExpenseService {
  /**
   * List expenses with filters
   */
  async list(params?: {
    page?: number;
    page_size?: number;
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
    category_id?: number;
    payment_method?: PaymentMethod;
    include_deleted?: boolean;
  }): Promise<ExpenseListResponse> {
    try {
      const response = await api.get('/expenses', { params });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get a specific expense by ID
   */
  async get(id: number): Promise<ExpenseWithCategory> {
    try {
      const response = await api.get(`/expenses/${id}`);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Create a new expense
   */
  async create(data: ExpenseCreate): Promise<ExpenseWithCategory> {
    try {
      const response = await api.post('/expenses', data);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Update an expense
   */
  async update(id: number, data: ExpenseUpdate): Promise<ExpenseWithCategory> {
    try {
      const response = await api.put(`/expenses/${id}`, data);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Delete an expense (soft delete)
   */
  async delete(id: number): Promise<void> {
    try {
      await api.delete(`/expenses/${id}`);
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Restore a deleted expense
   */
  async restore(id: number): Promise<ExpenseWithCategory> {
    try {
      const response = await api.post(`/expenses/${id}/restore`);
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get expense summary/statistics
   */
  async getSummary(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
  }): Promise<ExpenseSummary> {
    try {
      const response = await api.get('/expenses/summary/stats', { params });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }
}

export default new ExpenseService();

