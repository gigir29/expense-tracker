import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import expenseService from '../services/expenses';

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
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError(null);

    try {
      // Get current month and year
      const now = new Date();
      const currentMonth = now.getMonth() + 1;
      const currentYear = now.getFullYear();

      // Fetch dashboard data
      const [statsRes, expensesRes, monthlyStatsRes] = await Promise.all([
        expenseService.getSummary(),
        expenseService.list({ page_size: 5 }),
        expenseService.getSummary({ month: currentMonth, year: currentYear }),
      ]);

      // Transform the summary data to match our interface
      const transformedStats = {
        total_expenses: statsRes.total_expenses,
        total_amount: statsRes.total_amount,
        average_expense: statsRes.average_amount,
        expenses_this_month: monthlyStatsRes.total_expenses,
        amount_this_month: monthlyStatsRes.total_amount,
        change_percentage: undefined, // This would need comparison data
      };

      setStats(transformedStats);
      setRecentExpenses(expensesRes.expenses || []);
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

  if (isLoading) {
    return (
      <div className="dashboard-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard-container">
        <div className="error-container">
          <h3>Error</h3>
          <p>{error}</p>
          <button onClick={loadDashboardData} className="btn-primary">
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-container">
      {/* Header */}
      <header className="dashboard-header">
        <div className="dashboard-header-content">
          <div>
            <h1>Dashboard</h1>
            <p>Welcome back, {user?.full_name}!</p>
          </div>
          <Link to="/expenses/new" className="btn-primary">
            <span>+</span> Add Expense
          </Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="dashboard-main">
        {/* Stats Grid */}
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon bg-blue-500">
              <span>📊</span>
            </div>
            <div className="stat-content">
              <h3>Total Expenses</h3>
              <p className="stat-value">{stats?.total_expenses || 0}</p>
            </div>
          </div>
          
          <div className="stat-card">
            <div className="stat-icon bg-green-500">
              <span>💰</span>
            </div>
            <div className="stat-content">
              <h3>Total Spent</h3>
              <p className="stat-value">{formatCurrency(stats?.total_amount || 0)}</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon bg-yellow-500">
              <span>📈</span>
            </div>
            <div className="stat-content">
              <h3>Average Expense</h3>
              <p className="stat-value">{formatCurrency(stats?.average_expense || 0)}</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon bg-purple-500">
              <span>📅</span>
            </div>
            <div className="stat-content">
              <h3>This Month</h3>
              <p className="stat-value">{formatCurrency(stats?.amount_this_month || 0)}</p>
              {stats?.change_percentage && (
                <p className={`stat-trend ${stats.change_percentage < 0 ? 'positive' : 'negative'}`}>
                  {stats.change_percentage < 0 ? '↓' : '↑'} {Math.abs(stats.change_percentage)}% vs last month
                </p>
              )}
            </div>
          </div>
        </div>

        {/* Recent Expenses */}
        <div className="recent-expenses">
          <div className="section-header">
            <h2>Recent Expenses</h2>
            <Link to="/expenses" className="btn-secondary">View All</Link>
          </div>
          
          {recentExpenses.length > 0 ? (
            <div className="expenses-list">
              {recentExpenses.map((expense) => (
                <div key={expense.id} className="expense-item">
                  <div className="expense-info">
                    <h4>{expense.description}</h4>
                    <p>{expense.category?.name || 'No Category'}</p>
                  </div>
                  <div className="expense-amount">
                    <span className="amount">{formatCurrency(expense.amount)}</span>
                    <span className="date">
                      {new Date(expense.date).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <p>No expenses yet. <Link to="/expenses/new">Add your first expense</Link></p>
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="quick-actions">
          <h2>Quick Actions</h2>
          <div className="actions-grid">
            <Link to="/expenses/new" className="action-card">
              <span className="action-icon">➕</span>
              <h3>Add Expense</h3>
              <p>Record a new expense</p>
            </Link>
            <Link to="/expenses" className="action-card">
              <span className="action-icon">📋</span>
              <h3>View Expenses</h3>
              <p>See all your expenses</p>
            </Link>
            <Link to="/reports" className="action-card">
              <span className="action-icon">📊</span>
              <h3>Reports</h3>
              <p>Analyze your spending</p>
            </Link>
            <Link to="/categories" className="action-card">
              <span className="action-icon">🏷️</span>
              <h3>Categories</h3>
              <p>Manage categories</p>
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}

