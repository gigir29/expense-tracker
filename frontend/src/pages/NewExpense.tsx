import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useNotification } from '../context/NotificationContext';
import expenseService from '../services/expenses';
import categoryService from '../services/categories';

interface Category {
  id: number;
  name: string;
  color: string;
}

interface ExpenseFormData {
  amount: number | string;
  date: string;
  description?: string;
  category_id: number | string;
  payment_method: string;
}

const paymentMethods = [
  'Cash',
  'Credit Card',
  'Debit Card',
  'Bank Transfer',
  'Other',
];

export default function NewExpense() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { success, error: notifyError } = useNotification();
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingCategories, setIsLoadingCategories] = useState(true);

  const [formData, setFormData] = useState<ExpenseFormData>({
    amount: '',
    date: new Date().toISOString().split('T')[0], // Today's date
    description: '',
    category_id: '',
    payment_method: 'Cash',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    loadCategories();
  }, []);

  const loadCategories = async () => {
    try {
      setIsLoadingCategories(true);
      const categoriesData = await categoryService.list();
      setCategories(categoriesData.categories || categoriesData);
    } catch (err) {
      console.error('Failed to load categories:', err);
      notifyError('Failed to load categories');
    } finally {
      setIsLoadingCategories(false);
    }
  };

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};

    // Amount validation
    if (!formData.amount) {
      newErrors.amount = 'Amount is required';
    } else if (Number(formData.amount) <= 0) {
      newErrors.amount = 'Amount must be greater than 0';
    }

    // Date validation
    if (!formData.date) {
      newErrors.date = 'Date is required';
    } else if (new Date(formData.date) > new Date()) {
      newErrors.date = 'Date cannot be in the future';
    }

    // Category validation
    if (!formData.category_id) {
      newErrors.category_id = 'Category is required';
    }

    // Payment method validation
    if (!formData.payment_method) {
      newErrors.payment_method = 'Payment method is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setIsLoading(true);

    try {
      await expenseService.create({
        amount: Number(formData.amount),
        date: formData.date,
        description: formData.description || undefined,
        category_id: Number(formData.category_id),
        payment_method: formData.payment_method as any,
      });

      success('Expense added successfully!');
      navigate('/expenses');
    } catch (err: any) {
      console.error('Failed to create expense:', err);
      notifyError(err.message || 'Failed to create expense');
    } finally {
      setIsLoading(false);
    }
  };

  const handleChange = (field: keyof ExpenseFormData, value: any) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: '' }));
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: user?.currency || 'USD',
    }).format(amount);
  };

  if (isLoadingCategories) {
    return (
      <div className="expense-form-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading categories...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="expense-form-container">
      <div className="expense-form-header">
        <h1>Add New Expense</h1>
        <p>Record a new expense to track your spending</p>
      </div>

      <div className="expense-form-card">
        <form onSubmit={handleSubmit} className="expense-form">
          <div className="form-row">
            {/* Amount */}
            <div className="form-group">
              <label htmlFor="amount" className="form-label">
                Amount <span className="required">*</span>
              </label>
              <input
                id="amount"
                name="amount"
                type="number"
                value={formData.amount}
                onChange={(e) => handleChange('amount', e.target.value)}
                className={`input-field ${errors.amount ? 'error' : ''}`}
                placeholder="0.00"
                min="0"
                step="0.01"
                required
                disabled={isLoading}
              />
              {errors.amount && <p className="form-error">{errors.amount}</p>}
            </div>

            {/* Date */}
            <div className="form-group">
              <label htmlFor="date" className="form-label">
                Date <span className="required">*</span>
              </label>
              <input
                id="date"
                name="date"
                type="date"
                value={formData.date}
                onChange={(e) => handleChange('date', e.target.value)}
                className={`input-field ${errors.date ? 'error' : ''}`}
                max={new Date().toISOString().split('T')[0]}
                required
                disabled={isLoading}
              />
              {errors.date && <p className="form-error">{errors.date}</p>}
            </div>
          </div>

          {/* Category */}
          <div className="form-group">
            <label htmlFor="category_id" className="form-label">
              Category <span className="required">*</span>
            </label>
            <select
              id="category_id"
              name="category_id"
              value={formData.category_id}
              onChange={(e) => handleChange('category_id', e.target.value)}
              className={`input-field ${errors.category_id ? 'error' : ''}`}
              required
              disabled={isLoading}
            >
              <option value="">Select a category</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
            {errors.category_id && <p className="form-error">{errors.category_id}</p>}
          </div>

          {/* Payment Method */}
          <div className="form-group">
            <label htmlFor="payment_method" className="form-label">
              Payment Method <span className="required">*</span>
            </label>
            <select
              id="payment_method"
              name="payment_method"
              value={formData.payment_method}
              onChange={(e) => handleChange('payment_method', e.target.value)}
              className={`input-field ${errors.payment_method ? 'error' : ''}`}
              required
              disabled={isLoading}
            >
              {paymentMethods.map((method) => (
                <option key={method} value={method}>
                  {method}
                </option>
              ))}
            </select>
            {errors.payment_method && <p className="form-error">{errors.payment_method}</p>}
          </div>

          {/* Description */}
          <div className="form-group">
            <label htmlFor="description" className="form-label">
              Description (optional)
            </label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={(e) => handleChange('description', e.target.value)}
              className="input-field textarea-field"
              rows={3}
              placeholder="Add notes about this expense..."
              disabled={isLoading}
            />
          </div>

          {/* Actions */}
          <div className="form-actions">
            <button
              type="button"
              className="btn-secondary"
              onClick={() => navigate('/expenses')}
              disabled={isLoading}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={isLoading}
            >
              {isLoading ? 'Adding...' : 'Add Expense'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
