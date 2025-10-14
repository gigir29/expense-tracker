import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  StatsCard,
  RecentExpenses,
  CategoryPieChart,
  MonthlyTrendChart,
} from '../components';
import expenseService from '../services/expenses';
import reportService from '../services/reports';

interface DashboardStats {
  total_expenses: number;
  total_amount: number;
  average_expense: number;
  expenses_this_month: number;
  amount_this_month: number;
  change_percentage?: number;
}

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentExpenses, setRecentExpenses] = useState<any[]>([]);
  const [categoryData, setCategoryData] = useState<any[]>([]);
  const [monthlyData, setMonthlyData] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError(null);

    try {
      // Fetch all dashboard data in parallel
      const [statsRes, expensesRes, categoryRes, monthlyRes] = await Promise.all([
        expenseService.getExpenseSummary(),
        expenseService.getExpenses({ limit: 5, sort_by: 'date', sort_order: 'desc' }),
        reportService.getCategoryAnalysis(),
        reportService.getMonthlyReport(new Date().getMonth() + 1, new Date().getFullYear()),
      ]);

      setStats(statsRes);
      setRecentExpenses(expensesRes.items || expensesRes);
      
      // Transform category analysis data
      if (categoryRes.categories) {
        const transformedCategories = categoryRes.categories.map((cat: any) => ({
          category: cat.category_name,
          total: cat.total_amount,
          percentage: cat.percentage,
          color: cat.color || '#6366f1',
        }));
        setCategoryData(transformedCategories);
      }

      // Transform monthly data (get last 6 months)
      if (monthlyRes) {
        const months = [];
        const now = new Date();
        for (let i = 5; i >= 0; i--) {
          const date = new Date(now.getFullYear(), now.getMonth() - i, 1);
          months.push({
            month: date.toLocaleDateString('en-US', { month: 'short', year: '2-digit' }),
            total: 0,
            expenses_count: 0,
          });
        }
        // Here you would populate with actual data from API
        // For now, using mock data structure
        setMonthlyData(months);
      }
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
      setError('Failed to load dashboard data. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: user?.currency || 'USD',
    }).format(amount);
  };

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <svg
            className="mx-auto h-12 w-12 text-red-500"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <h3 className="mt-2 text-lg font-medium text-gray-900">Error</h3>
          <p className="mt-1 text-sm text-gray-500">{error}</p>
          <button
            onClick={loadDashboardData}
            className="mt-4 inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
              <p className="text-sm text-gray-500 mt-1">
                Welcome back, {user?.full_name}!
              </p>
            </div>
            <Link
              to="/expenses/new"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
            >
              <svg
                className="-ml-1 mr-2 h-5 w-5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 4v16m8-8H4"
                />
              </svg>
              Add Expense
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatsCard
            title="Total Expenses"
            value={stats?.total_expenses || 0}
            icon={
              <svg
                className="h-6 w-6"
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
            }
            colorClass="bg-blue-500"
          />
          
          <StatsCard
            title="Total Spent"
            value={formatCurrency(stats?.total_amount || 0)}
            icon={
              <svg
                className="h-6 w-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
            }
            colorClass="bg-green-500"
          />

          <StatsCard
            title="Average Expense"
            value={formatCurrency(stats?.average_expense || 0)}
            icon={
              <svg
                className="h-6 w-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
                />
              </svg>
            }
            colorClass="bg-yellow-500"
          />

          <StatsCard
            title="This Month"
            value={formatCurrency(stats?.amount_this_month || 0)}
            icon={
              <svg
                className="h-6 w-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            }
            trend={
              stats?.change_percentage
                ? {
                    value: stats.change_percentage,
                    label: 'vs last month',
                    isPositive: stats.change_percentage < 0,
                  }
                : undefined
            }
            colorClass="bg-purple-500"
          />
        </div>

        {/* Charts and Recent Expenses */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <CategoryPieChart
            data={categoryData}
            isLoading={isLoading}
            currency={user?.currency}
          />
          <MonthlyTrendChart
            data={monthlyData}
            isLoading={isLoading}
            currency={user?.currency}
          />
        </div>

        {/* Recent Expenses */}
        <RecentExpenses
          expenses={recentExpenses}
          isLoading={isLoading}
          currency={user?.currency}
        />
      </main>
    </div>
  );
}

