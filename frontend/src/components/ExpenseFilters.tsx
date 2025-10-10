import { useState, useEffect } from 'react';
import { Input, Button } from './';
import { format } from 'date-fns';

interface Category {
  id: number;
  name: string;
  color: string;
}

interface ExpenseFiltersProps {
  categories: Category[];
  onFilterChange: (filters: ExpenseFilterValues) => void;
  onReset: () => void;
  isLoading?: boolean;
}

export interface ExpenseFilterValues {
  date_from?: string;
  date_to?: string;
  category_id?: number;
  payment_method?: string;
  min_amount?: number;
  max_amount?: number;
  search?: string;
}

const paymentMethods = [
  'Cash',
  'Credit Card',
  'Debit Card',
  'Bank Transfer',
  'Other',
];

export default function ExpenseFilters({
  categories,
  onFilterChange,
  onReset,
  isLoading = false,
}: ExpenseFiltersProps) {
  const [filters, setFilters] = useState<ExpenseFilterValues>({});
  const [isExpanded, setIsExpanded] = useState(false);

  useEffect(() => {
    // Debounce filter changes
    const timer = setTimeout(() => {
      onFilterChange(filters);
    }, 500);

    return () => clearTimeout(timer);
  }, [filters]);

  const handleChange = (field: keyof ExpenseFilterValues, value: any) => {
    setFilters((prev) => ({
      ...prev,
      [field]: value || undefined,
    }));
  };

  const handleReset = () => {
    setFilters({});
    onReset();
  };

  const activeFiltersCount = Object.values(filters).filter(Boolean).length;

  return (
    <div className="bg-white shadow-sm rounded-lg p-4 mb-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <h3 className="text-lg font-medium text-gray-900">Filters</h3>
          {activeFiltersCount > 0 && (
            <span className="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800">
              {activeFiltersCount} active
            </span>
          )}
        </div>
        <div className="flex items-center space-x-2">
          {activeFiltersCount > 0 && (
            <Button variant="secondary" size="sm" onClick={handleReset}>
              Reset
            </Button>
          )}
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="text-gray-500 hover:text-gray-700"
          >
            <svg
              className={`h-5 w-5 transform transition-transform ${
                isExpanded ? 'rotate-180' : ''
              }`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 9l-7 7-7-7"
              />
            </svg>
          </button>
        </div>
      </div>

      {isExpanded && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {/* Search */}
          <Input
            label="Search"
            type="text"
            placeholder="Search description..."
            value={filters.search || ''}
            onChange={(e) => handleChange('search', e.target.value)}
            disabled={isLoading}
          />

          {/* Date From */}
          <Input
            label="From Date"
            type="date"
            value={filters.date_from || ''}
            onChange={(e) => handleChange('date_from', e.target.value)}
            disabled={isLoading}
            max={filters.date_to || format(new Date(), 'yyyy-MM-dd')}
          />

          {/* Date To */}
          <Input
            label="To Date"
            type="date"
            value={filters.date_to || ''}
            onChange={(e) => handleChange('date_to', e.target.value)}
            disabled={isLoading}
            min={filters.date_from}
            max={format(new Date(), 'yyyy-MM-dd')}
          />

          {/* Category */}
          <div>
            <label htmlFor="filter-category" className="block text-sm font-medium text-gray-700 mb-1">
              Category
            </label>
            <select
              id="filter-category"
              value={filters.category_id || ''}
              onChange={(e) =>
                handleChange('category_id', e.target.value ? Number(e.target.value) : undefined)
              }
              disabled={isLoading}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            >
              <option value="">All Categories</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </div>

          {/* Payment Method */}
          <div>
            <label htmlFor="filter-payment-method" className="block text-sm font-medium text-gray-700 mb-1">
              Payment Method
            </label>
            <select
              id="filter-payment-method"
              value={filters.payment_method || ''}
              onChange={(e) => handleChange('payment_method', e.target.value)}
              disabled={isLoading}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            >
              <option value="">All Methods</option>
              {paymentMethods.map((method) => (
                <option key={method} value={method}>
                  {method}
                </option>
              ))}
            </select>
          </div>

          {/* Min Amount */}
          <Input
            label="Min Amount"
            type="number"
            placeholder="0.00"
            value={filters.min_amount || ''}
            onChange={(e) =>
              handleChange('min_amount', e.target.value ? Number(e.target.value) : undefined)
            }
            disabled={isLoading}
            min="0"
            step="0.01"
          />

          {/* Max Amount */}
          <Input
            label="Max Amount"
            type="number"
            placeholder="0.00"
            value={filters.max_amount || ''}
            onChange={(e) =>
              handleChange('max_amount', e.target.value ? Number(e.target.value) : undefined)
            }
            disabled={isLoading}
            min={filters.min_amount || "0"}
            step="0.01"
          />
        </div>
      )}
    </div>
  );
}

