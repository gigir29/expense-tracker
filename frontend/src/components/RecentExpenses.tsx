import { Link } from 'react-router-dom';
import { format } from 'date-fns';
import { Card } from './';

interface Expense {
  id: number;
  description: string;
  amount: number;
  date: string;
  category?: {
    name: string;
    color: string;
  };
  payment_method: string;
}

interface RecentExpensesProps {
  expenses: Expense[];
  isLoading?: boolean;
  currency?: string;
}

export default function RecentExpenses({
  expenses,
  isLoading = false,
  currency = 'USD',
}: RecentExpensesProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  };

  if (isLoading) {
    return (
      <Card title="Recent Expenses">
        <div className="space-y-4">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="animate-pulse flex items-center justify-between">
              <div className="flex-1">
                <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-1/4"></div>
              </div>
              <div className="h-6 bg-gray-200 rounded w-20"></div>
            </div>
          ))}
        </div>
      </Card>
    );
  }

  if (expenses.length === 0) {
    return (
      <Card title="Recent Expenses">
        <div className="text-center py-8">
          <svg
            className="mx-auto h-12 w-12 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">No expenses</h3>
          <p className="mt-1 text-sm text-gray-500">
            Get started by creating a new expense.
          </p>
          <div className="mt-6">
            <Link
              to="/expenses/new"
              className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
            >
              Add Expense
            </Link>
          </div>
        </div>
      </Card>
    );
  }

  return (
    <Card
      title="Recent Expenses"
      footer={
        <Link
          to="/expenses"
          className="text-sm font-medium text-primary-600 hover:text-primary-700"
        >
          View all expenses →
        </Link>
      }
    >
      <div className="space-y-4">
        {expenses.map((expense) => (
          <div
            key={expense.id}
            className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0"
          >
            <div className="flex items-center flex-1 min-w-0">
              {expense.category && (
                <div
                  className="w-10 h-10 rounded-full flex-shrink-0 flex items-center justify-center text-white font-semibold text-sm mr-3"
                  style={{ backgroundColor: expense.category.color }}
                >
                  {expense.category.name.charAt(0).toUpperCase()}
                </div>
              )}
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-900 truncate">
                  {expense.description}
                </p>
                <div className="flex items-center text-xs text-gray-500 mt-1">
                  <span>{format(new Date(expense.date), 'MMM dd, yyyy')}</span>
                  {expense.category && (
                    <>
                      <span className="mx-2">•</span>
                      <span>{expense.category.name}</span>
                    </>
                  )}
                  <span className="mx-2">•</span>
                  <span>{expense.payment_method}</span>
                </div>
              </div>
            </div>
            <div className="ml-4 flex-shrink-0">
              <p className="text-sm font-semibold text-gray-900">
                {formatCurrency(expense.amount)}
              </p>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

