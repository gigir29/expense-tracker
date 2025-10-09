import api, { handleApiError } from './api';
import { PaymentMethod } from './expenses';

// Types
export interface MonthlyReport {
  month: number;
  year: number;
  total_amount: number;
  total_expenses: number;
  average_amount: number;
  categories: CategoryExpense[];
  payment_methods: PaymentMethodExpense[];
}

export interface CategoryExpense {
  category_id: number;
  category_name: string;
  total_amount: number;
  expense_count: number;
  percentage: number;
}

export interface PaymentMethodExpense {
  payment_method: PaymentMethod;
  total_amount: number;
  expense_count: number;
  percentage: number;
}

export interface DateRangeReport {
  date_from: string;
  date_to: string;
  total_amount: number;
  total_expenses: number;
  average_amount: number;
  daily_totals: DailyTotal[];
}

export interface DailyTotal {
  date: string;
  total_amount: number;
  expense_count: number;
}

export interface Statistics {
  total_expenses: number;
  total_amount: number;
  average_amount: number;
  min_amount: number;
  max_amount: number;
  most_used_category?: string;
  most_used_payment_method?: string;
}

// Reports Service
class ReportsService {
  /**
   * Get monthly report
   */
  async getMonthlyReport(month: number, year: number): Promise<MonthlyReport> {
    try {
      const response = await api.get('/reports/monthly', {
        params: { month, year },
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get date range report
   */
  async getDateRangeReport(
    date_from: string,
    date_to: string
  ): Promise<DateRangeReport> {
    try {
      const response = await api.get('/reports/date-range', {
        params: { date_from, date_to },
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get general statistics
   */
  async getStatistics(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
  }): Promise<Statistics> {
    try {
      const response = await api.get('/reports/statistics', { params });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get expenses by category
   */
  async getByCategory(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
  }): Promise<CategoryExpense[]> {
    try {
      const response = await api.get('/reports/by-category', { params });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Get expenses by payment method
   */
  async getByPaymentMethod(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
  }): Promise<PaymentMethodExpense[]> {
    try {
      const response = await api.get('/reports/by-payment-method', {
        params,
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Export expenses to CSV
   */
  async exportCSV(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
    category_id?: number;
    payment_method?: PaymentMethod;
    include_deleted?: boolean;
  }): Promise<Blob> {
    try {
      const response = await api.get('/exports/csv', {
        params,
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }

  /**
   * Export expenses to PDF
   */
  async exportPDF(params?: {
    date_from?: string;
    date_to?: string;
    month?: number;
    year?: number;
  }): Promise<Blob> {
    try {
      const response = await api.get('/exports/pdf', {
        params,
        responseType: 'blob',
      });
      return response.data;
    } catch (error) {
      throw new Error(handleApiError(error));
    }
  }
}

export default new ReportsService();

