import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useNotification } from '../context/NotificationContext';
import { ConfirmModal } from '../components';
import expenseService from '../services/expenses';
import categoryService from '../services/categories';

interface Expense {
  id: number;
  amount: number;
  date: string;
  description?: string;
  payment_method: string;
  category?: {
    id: number;
    name: string;
    color: string;
  };
}

interface Category {
  id: number;
  name: string;
  color: string;
}

export default function Expenses() {
  const { user } = useAuth();
  const { success, error: notifyError } = useNotification();
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Delete confirmation modal
  const [deleteModal, setDeleteModal] = useState<{
    isOpen: boolean;
    expenseId: number | null;
    expenseDescription: string;
  }>({
    isOpen: false,
    expenseId: null,
    expenseDescription: '',
  });

  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const itemsPerPage = 10;

  // Filters
  const [filters, setFilters] = useState({
    category_id: '',
    payment_method: '',
    date_from: '',
    date_to: '',
  });

  useEffect(() => {
    loadCategories();
  }, []);

  useEffect(() => {
    loadExpenses();
  }, [currentPage, filters]);

  const loadCategories = async () => {
    try {
      const response = await categoryService.list();
      setCategories(response.categories || response);
    } catch (error) {
      console.error('Failed to load categories:', error);
    }
  };

  const loadExpenses = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const params = {
        page: currentPage,
        page_size: itemsPerPage,
        ...Object.fromEntries(Object.entries(filters).filter(([_, v]) => v !== '')),
      };

      const response = await expenseService.list(params);
      
      setExpenses(response.expenses || []);
      setTotalPages(response.total_pages || Math.ceil((response.total || 0) / itemsPerPage));
      setTotalItems(response.total || 0);
    } catch (err) {
      console.error('Failed to load expenses:', err);
      setError('Failed to load expenses. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const openDeleteModal = (id: number, description: string) => {
    setDeleteModal({
      isOpen: true,
      expenseId: id,
      expenseDescription: description,
    });
  };

  const closeDeleteModal = () => {
    setDeleteModal({
      isOpen: false,
      expenseId: null,
      expenseDescription: '',
    });
  };

  const handleDeleteExpense = async () => {
    if (!deleteModal.expenseId) return;

    try {
      await expenseService.delete(deleteModal.expenseId);
      success('Expense deleted successfully');
      loadExpenses();
      closeDeleteModal();
    } catch (err: any) {
      console.error('Failed to delete expense:', err);
      notifyError(err.message || 'Failed to delete expense');
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: user?.currency || 'USD',
    }).format(amount);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString();
  };

  const handleFilterChange = (field: string, value: string) => {
    setFilters(prev => ({ ...prev, [field]: value }));
    setCurrentPage(1);
  };

  const resetFilters = () => {
    setFilters({
      category_id: '',
      payment_method: '',
      date_from: '',
      date_to: '',
    });
    setCurrentPage(1);
  };

  if (isLoading && expenses.length === 0) {
    return (
      <div className="expenses-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading expenses...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="expenses-container">
      {/* Header */}
      <div className="expenses-header">
        <div className="expenses-header-content">
          <div>
            <h1>Expenses</h1>
            <p>Manage and track all your expenses</p>
          </div>
          <div className="expenses-actions">
            <Link to="/dashboard" className="btn-secondary">
              ← Back to Dashboard
            </Link>
            <Link to="/expenses/new" className="btn-primary">
              + Add Expense
            </Link>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="expenses-filters">
        <div className="filters-row">
          <div className="filter-group">
            <label htmlFor="category-filter" className="filter-label">Category</label>
            <select
              id="category-filter"
              value={filters.category_id}
              onChange={(e) => handleFilterChange('category_id', e.target.value)}
              className="filter-select"
            >
              <option value="">All Categories</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="payment-filter" className="filter-label">Payment Method</label>
            <select
              id="payment-filter"
              value={filters.payment_method}
              onChange={(e) => handleFilterChange('payment_method', e.target.value)}
              className="filter-select"
            >
              <option value="">All Methods</option>
              <option value="Cash">Cash</option>
              <option value="Credit Card">Credit Card</option>
              <option value="Debit Card">Debit Card</option>
              <option value="Bank Transfer">Bank Transfer</option>
              <option value="Other">Other</option>
            </select>
          </div>

          <div className="filter-group">
            <label htmlFor="date-from" className="filter-label">From Date</label>
            <input
              id="date-from"
              type="date"
              value={filters.date_from}
              onChange={(e) => handleFilterChange('date_from', e.target.value)}
              className="filter-input"
            />
          </div>

          <div className="filter-group">
            <label htmlFor="date-to" className="filter-label">To Date</label>
            <input
              id="date-to"
              type="date"
              value={filters.date_to}
              onChange={(e) => handleFilterChange('date_to', e.target.value)}
              className="filter-input"
            />
          </div>

          <div className="filter-actions">
            <button onClick={resetFilters} className="btn-secondary">
              Reset Filters
            </button>
          </div>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <div className="error-container">
          <p>{error}</p>
          <button onClick={loadExpenses} className="btn-primary">
            Retry
          </button>
        </div>
      )}

      {/* Expenses Table */}
      <div className="expenses-table-container">
        {expenses.length > 0 ? (
          <table className="expenses-table">
            <thead>
              <tr>
                <th>Description</th>
                <th>Category</th>
                <th>Amount</th>
                <th>Payment Method</th>
                <th>Date</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((expense) => (
                <tr key={expense.id}>
                  <td>
                    <div className="expense-description">
                      {expense.description || 'No description'}
                    </div>
                  </td>
                  <td>
                    <div className="expense-category">
                      <span 
                        className="category-color" 
                        style={{ backgroundColor: expense.category?.color || '#6b7280' }}
                      ></span>
                      {expense.category?.name || 'No Category'}
                    </div>
                  </td>
                  <td className="expense-amount">
                    {formatCurrency(expense.amount)}
                  </td>
                  <td className="expense-payment">
                    {expense.payment_method}
                  </td>
                  <td className="expense-date">
                    {formatDate(expense.date)}
                  </td>
                         <td className="expense-actions">
                           <button
                             onClick={() => openDeleteModal(expense.id, expense.description || 'this expense')}
                             className="btn-danger btn-sm"
                             title="Delete expense"
                           >
                             🗑️
                           </button>
                         </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">📊</div>
            <h3>No expenses found</h3>
            <p>Start tracking your expenses by adding your first one.</p>
            <Link to="/expenses/new" className="btn-primary">
              Add Your First Expense
            </Link>
          </div>
        )}
      </div>

      {/* Pagination */}
      {!isLoading && totalPages > 1 && (
        <div className="pagination-container">
          <div className="pagination-info">
            Showing {((currentPage - 1) * itemsPerPage) + 1} to {Math.min(currentPage * itemsPerPage, totalItems)} of {totalItems} expenses
          </div>
          <div className="pagination-controls">
            <button
              onClick={() => setCurrentPage(prev => Math.max(1, prev - 1))}
              disabled={currentPage === 1}
              className="pagination-btn"
            >
              ← Previous
            </button>
            <span className="pagination-page">
              Page {currentPage} of {totalPages}
            </span>
            <button
              onClick={() => setCurrentPage(prev => Math.min(totalPages, prev + 1))}
              disabled={currentPage === totalPages}
              className="pagination-btn"
            >
              Next →
            </button>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      <ConfirmModal
        isOpen={deleteModal.isOpen}
        onClose={closeDeleteModal}
        onConfirm={handleDeleteExpense}
        title="Delete Expense"
        message={`Are you sure you want to delete "${deleteModal.expenseDescription}"? This action cannot be undone.`}
        confirmText="Delete"
        cancelText="Cancel"
        type="danger"
      />
    </div>
  );
}

