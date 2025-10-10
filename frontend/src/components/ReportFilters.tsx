import { useState } from 'react';
import { Button, Input } from './';
import { format, subMonths } from 'date-fns';

export interface ReportFilterValues {
  date_from?: string;
  date_to?: string;
  report_type: 'monthly' | 'custom' | 'comparison';
  month?: number;
  year?: number;
}

interface ReportFiltersProps {
  onFilterChange: (filters: ReportFilterValues) => void;
  isLoading?: boolean;
}

export default function ReportFilters({
  onFilterChange,
  isLoading = false,
}: ReportFiltersProps) {
  const currentDate = new Date();
  const [filters, setFilters] = useState<ReportFilterValues>({
    report_type: 'monthly',
    month: currentDate.getMonth() + 1,
    year: currentDate.getFullYear(),
  });

  const handleChange = (field: keyof ReportFilterValues, value: any) => {
    const newFilters = {
      ...filters,
      [field]: value,
    };
    setFilters(newFilters);
  };

  const handleApply = () => {
    onFilterChange(filters);
  };

  const handleQuickFilter = (type: 'this-month' | 'last-month' | 'last-3-months' | 'last-6-months') => {
    const now = new Date();
    let newFilters: ReportFilterValues;

    if (type === 'this-month') {
      newFilters = {
        report_type: 'monthly',
        month: now.getMonth() + 1,
        year: now.getFullYear(),
      };
    } else if (type === 'last-month') {
      const lastMonth = subMonths(now, 1);
      newFilters = {
        report_type: 'monthly',
        month: lastMonth.getMonth() + 1,
        year: lastMonth.getFullYear(),
      };
    } else if (type === 'last-3-months') {
      newFilters = {
        report_type: 'custom',
        date_from: format(subMonths(now, 3), 'yyyy-MM-dd'),
        date_to: format(now, 'yyyy-MM-dd'),
      };
    } else {
      // last-6-months
      newFilters = {
        report_type: 'custom',
        date_from: format(subMonths(now, 6), 'yyyy-MM-dd'),
        date_to: format(now, 'yyyy-MM-dd'),
      };
    }

    setFilters(newFilters);
    onFilterChange(newFilters);
  };

  // Generate month options
  const months = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];

  // Generate year options (last 5 years)
  const years = Array.from({ length: 5 }, (_, i) => currentDate.getFullYear() - i);

  return (
    <div className="bg-white shadow-sm rounded-lg p-6 mb-6">
      <h3 className="text-lg font-medium text-gray-900 mb-4">Report Filters</h3>

      {/* Quick Filters */}
      <div className="mb-6">
        <p className="block text-sm font-medium text-gray-700 mb-2">
          Quick Filters
        </p>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => handleQuickFilter('this-month')}
            disabled={isLoading}
            className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 disabled:opacity-50"
          >
            This Month
          </button>
          <button
            onClick={() => handleQuickFilter('last-month')}
            disabled={isLoading}
            className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 disabled:opacity-50"
          >
            Last Month
          </button>
          <button
            onClick={() => handleQuickFilter('last-3-months')}
            disabled={isLoading}
            className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 disabled:opacity-50"
          >
            Last 3 Months
          </button>
          <button
            onClick={() => handleQuickFilter('last-6-months')}
            disabled={isLoading}
            className="px-3 py-1.5 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 disabled:opacity-50"
          >
            Last 6 Months
          </button>
        </div>
      </div>

      {/* Report Type */}
      <div className="mb-6">
        <label htmlFor="report-type" className="block text-sm font-medium text-gray-700 mb-2">
          Report Type
        </label>
        <select
          id="report-type"
          value={filters.report_type}
          onChange={(e) => handleChange('report_type', e.target.value)}
          disabled={isLoading}
          className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
        >
          <option value="monthly">Monthly Report</option>
          <option value="custom">Custom Date Range</option>
          <option value="comparison">Month Comparison</option>
        </select>
      </div>

      {/* Monthly Report Fields */}
      {filters.report_type === 'monthly' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          <div>
            <label htmlFor="month" className="block text-sm font-medium text-gray-700 mb-1">
              Month
            </label>
            <select
              id="month"
              value={filters.month}
              onChange={(e) => handleChange('month', Number(e.target.value))}
              disabled={isLoading}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            >
              {months.map((month, index) => (
                <option key={month} value={index + 1}>
                  {month}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label htmlFor="year" className="block text-sm font-medium text-gray-700 mb-1">
              Year
            </label>
            <select
              id="year"
              value={filters.year}
              onChange={(e) => handleChange('year', Number(e.target.value))}
              disabled={isLoading}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
            >
              {years.map((year) => (
                <option key={year} value={year}>
                  {year}
                </option>
              ))}
            </select>
          </div>
        </div>
      )}

      {/* Custom Date Range Fields */}
      {filters.report_type === 'custom' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          <Input
            label="From Date"
            type="date"
            value={filters.date_from || ''}
            onChange={(e) => handleChange('date_from', e.target.value)}
            disabled={isLoading}
            max={filters.date_to || format(new Date(), 'yyyy-MM-dd')}
          />
          <Input
            label="To Date"
            type="date"
            value={filters.date_to || ''}
            onChange={(e) => handleChange('date_to', e.target.value)}
            disabled={isLoading}
            min={filters.date_from}
            max={format(new Date(), 'yyyy-MM-dd')}
          />
        </div>
      )}

      {/* Apply Button */}
      <div className="flex justify-end">
        <Button
          variant="primary"
          onClick={handleApply}
          isLoading={isLoading}
        >
          Generate Report
        </Button>
      </div>
    </div>
  );
}

