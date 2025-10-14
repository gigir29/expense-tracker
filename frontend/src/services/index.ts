export { default as api, handleApiError, isAuthenticated, getStoredUser, clearAuthData } from './api';
export { default as authService } from './auth';
export { default as categoryService } from './categories';
export { default as expenseService } from './expenses';
export { default as reportService } from './reports';

// Re-export types
export type { User, LoginCredentials, RegisterData, AuthResponse, PasswordChangeData, PasswordResetRequestData, PasswordResetData } from './auth';
export type { Category, CategoryCreate, CategoryUpdate, CategoryListResponse } from './categories';
export type {
  Expense,
  ExpenseWithCategory,
  ExpenseCreate,
  ExpenseUpdate,
  ExpenseListResponse,
  ExpenseSummary,
} from './expenses';
export type {
  MonthlyReport,
  CategoryExpense,
  PaymentMethodExpense,
  DateRangeReport,
  Statistics,
} from './reports';
export { PaymentMethod } from './expenses';

