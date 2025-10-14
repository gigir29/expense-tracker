import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  ExpenseTable,
  ExpenseFilters,
  ExpenseForm,
  Pagination,
  Modal,
  Button,
  Card,
} from '../components';
import expenseService from '../services/expenses';
import categoryService from '../services/categories';
import type { ExpenseFilterValues } from '../components/ExpenseFilters';

export default function Expenses() {
  const { user } = useAuth();
  const [expenses, setExpenses] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const itemsPerPage = 10;

  // Filters
  const [filters, setFilters] = useState<ExpenseFilterValues>({});

  // Modals
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedExpense, setSelectedExpense] = useState<any | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    loadCategories();
  }, []);

  useEffect(() => {
    loadExpenses();
  }, [currentPage, filters]);

  const loadCategories = async () => {
    try {
      const response = await categoryService.getCategories();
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
        ...filters,
      };

      const response = await expenseService.getExpenses(params);
      
      setExpenses(response.items || response);
      setTotalPages(response.total_pages || 1);
      setTotalItems(response.total || response.length);
    } catch (err) {
      console.error('Failed to load expenses:', err);
      setError('Failed to load expenses. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFilterChange = (newFilters: ExpenseFilterValues) => {
    setFilters(newFilters);
    setCurrentPage(1); // Reset to first page when filters change
  };

  const handleFilterReset = () => {
    setFilters({});
    setCurrentPage(1);
  };

  const handleAddExpense = async (data: any) => {
    setIsSubmitting(true);
    try {
      await expenseService.createExpense(data);
      setIsAddModalOpen(false);
      loadExpenses();
    } catch (error) {
      console.error('Failed to create expense:', error);
      throw error;
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleEditExpense = async (data: any) => {
    if (!selectedExpense) return;

    setIsSubmitting(true);
    try {
      await expenseService.updateExpense(selectedExpense.id, data);
      setIsEditModalOpen(false);
      setSelectedExpense(null);
      loadExpenses();
    } catch (error) {
      console.error('Failed to update expense:', error);
      throw error;
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDeleteExpense = async () => {
    if (!selectedExpense) return;

    setIsSubmitting(true);
    try {
      await expenseService.deleteExpense(selectedExpense.id);
      setIsDeleteModalOpen(false);
      setSelectedExpense(null);
      loadExpenses();
    } catch (error) {
      console.error('Failed to delete expense:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRestoreExpense = async (id: number) => {
    try {
      await expenseService.restoreExpense(id);
      loadExpenses();
    } catch (error) {
      console.error('Failed to restore expense:', error);
    }
  };

  const openEditModal = (expense: any) => {
    setSelectedExpense(expense);
    setIsEditModalOpen(true);
  };

  const openDeleteModal = (id: number) => {
    const expense = expenses.find((e) => e.id === id);
    setSelectedExpense(expense);
    setIsDeleteModalOpen(true);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Expenses</h1>
              <p className="text-sm text-gray-500 mt-1">
                Manage and track all your expenses
              </p>
            </div>
            <div className="flex items-center space-x-3">
              <Link to="/dashboard">
                <Button variant="secondary">
                  <svg
                    className="h-5 w-5 mr-2"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M10 19l-7-7m0 0l7-7m-7 7h18"
                    />
                  </svg>
                  Back to Dashboard
                </Button>
              </Link>
              <Button
                variant="primary"
                onClick={() => setIsAddModalOpen(true)}
              >
                <svg
                  className="h-5 w-5 mr-2"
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
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Filters */}
        <ExpenseFilters
          categories={categories}
          onFilterChange={handleFilterChange}
          onReset={handleFilterReset}
          isLoading={isLoading}
        />

        {/* Error State */}
        {error && (
          <Card className="mb-6">
            <div className="text-center py-4">
              <p className="text-red-600">{error}</p>
              <Button
                variant="primary"
                size="sm"
                onClick={loadExpenses}
                className="mt-4"
              >
                Retry
              </Button>
            </div>
          </Card>
        )}

        {/* Expenses Table */}
        <ExpenseTable
          expenses={expenses}
          onEdit={openEditModal}
          onDelete={openDeleteModal}
          onRestore={handleRestoreExpense}
          isLoading={isLoading}
          currency={user?.currency}
        />

        {/* Pagination */}
        {!isLoading && totalPages > 1 && (
          <div className="mt-6">
            <Pagination
              currentPage={currentPage}
              totalPages={totalPages}
              totalItems={totalItems}
              itemsPerPage={itemsPerPage}
              onPageChange={setCurrentPage}
              isLoading={isLoading}
            />
          </div>
        )}
      </main>

      {/* Add Expense Modal */}
      <Modal
        isOpen={isAddModalOpen}
        onClose={() => setIsAddModalOpen(false)}
        title="Add New Expense"
      >
        <ExpenseForm
          categories={categories}
          onSubmit={handleAddExpense}
          onCancel={() => setIsAddModalOpen(false)}
          isLoading={isSubmitting}
        />
      </Modal>

      {/* Edit Expense Modal */}
      <Modal
        isOpen={isEditModalOpen}
        onClose={() => {
          setIsEditModalOpen(false);
          setSelectedExpense(null);
        }}
        title="Edit Expense"
      >
        <ExpenseForm
          categories={categories}
          initialData={selectedExpense}
          onSubmit={handleEditExpense}
          onCancel={() => {
            setIsEditModalOpen(false);
            setSelectedExpense(null);
          }}
          isLoading={isSubmitting}
        />
      </Modal>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={isDeleteModalOpen}
        onClose={() => {
          setIsDeleteModalOpen(false);
          setSelectedExpense(null);
        }}
        title="Delete Expense"
        size="sm"
      >
        <div className="space-y-4">
          <p className="text-sm text-gray-500">
            Are you sure you want to delete this expense? This action can be undone later.
          </p>
          {selectedExpense && (
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="text-sm font-medium text-gray-900">
                {selectedExpense.description || 'No description'}
              </p>
              <p className="text-lg font-bold text-gray-900 mt-1">
                {new Intl.NumberFormat('en-US', {
                  style: 'currency',
                  currency: user?.currency || 'USD',
                }).format(selectedExpense.amount)}
              </p>
            </div>
          )}
          <div className="flex items-center justify-end space-x-3 pt-4 border-t border-gray-200">
            <Button
              variant="secondary"
              onClick={() => {
                setIsDeleteModalOpen(false);
                setSelectedExpense(null);
              }}
              disabled={isSubmitting}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleDeleteExpense}
              isLoading={isSubmitting}
              className="bg-red-600 hover:bg-red-700"
            >
              Delete
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

