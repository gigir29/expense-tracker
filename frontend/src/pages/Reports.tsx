import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useNotification } from '../context/NotificationContext';
import reportService from '../services/reports';

interface ReportData {
  total_amount: number;
  total_expenses: number;
  average_amount: number;
  categories?: Array<{
    category_name: string;
    total_amount: number;
    percentage: number;
    color: string;
  }>;
}

export default function Reports() {
  const { user } = useAuth();
  const { success, error: notifyError } = useNotification();
  const [reportData, setReportData] = useState<ReportData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isExporting, setIsExporting] = useState(false);

  // Filters
  const [filters, setFilters] = useState({
    report_type: 'monthly',
    month: new Date().getMonth() + 1,
    year: new Date().getFullYear(),
    date_from: '',
    date_to: '',
  });

  useEffect(() => {
    loadReportData();
  }, []);

  const loadReportData = async () => {
    setIsLoading(true);
    setError(null);

    try {
      let data: ReportData;

      if (filters.report_type === 'monthly' && filters.month && filters.year) {
        // Load monthly report
        const response = await reportService.getMonthlyReport(filters.month, filters.year);
        data = {
          total_amount: response.total_amount || 0,
          total_expenses: response.total_expenses || 0,
          average_amount: response.average_amount || 0,
          categories: response.categories || [],
        };
      } else if (filters.report_type === 'custom' && filters.date_from && filters.date_to) {
        // Load custom date range report
        const response = await reportService.getDateRangeReport(filters.date_from, filters.date_to);
        data = {
          total_amount: response.total_amount || 0,
          total_expenses: response.total_expenses || 0,
          average_amount: response.average_amount || 0,
          categories: [],
        };
      } else {
        // Load general statistics
        const response = await reportService.getStatistics();
        data = {
          total_amount: response.total_amount || 0,
          total_expenses: response.total_expenses || 0,
          average_amount: response.average_amount || 0,
          categories: [],
        };
      }

      setReportData(data);
    } catch (err) {
      console.error('Failed to load report data:', err);
      setError('Failed to load report. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFilterChange = (field: string, value: string | number) => {
    setFilters(prev => ({ ...prev, [field]: value }));
  };

  const handleExportCSV = async () => {
    setIsExporting(true);
    try {
      const params: any = {};
      
      if (filters.report_type === 'monthly' && filters.month && filters.year) {
        const startDate = new Date(filters.year, filters.month - 1, 1);
        const endDate = new Date(filters.year, filters.month, 0);
        params.date_from = startDate.toISOString().split('T')[0];
        params.date_to = endDate.toISOString().split('T')[0];
      } else if (filters.report_type === 'custom') {
        params.date_from = filters.date_from;
        params.date_to = filters.date_to;
      }

      const blob = await reportService.exportCSV(params);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `expenses-report-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      success('CSV exported successfully!');
    } catch (err: any) {
      console.error('Failed to export CSV:', err);
      notifyError(err.message || 'Failed to export CSV');
    } finally {
      setIsExporting(false);
    }
  };

  const handleExportPDF = async () => {
    setIsExporting(true);
    try {
      const params: any = {};
      
      if (filters.report_type === 'monthly' && filters.month && filters.year) {
        const startDate = new Date(filters.year, filters.month - 1, 1);
        const endDate = new Date(filters.year, filters.month, 0);
        params.date_from = startDate.toISOString().split('T')[0];
        params.date_to = endDate.toISOString().split('T')[0];
      } else if (filters.report_type === 'custom') {
        params.date_from = filters.date_from;
        params.date_to = filters.date_to;
      }

      const blob = await reportService.exportPDF(params);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `expenses-report-${new Date().toISOString().split('T')[0]}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      success('PDF exported successfully!');
    } catch (err: any) {
      console.error('Failed to export PDF:', err);
      notifyError(err.message || 'Failed to export PDF');
    } finally {
      setIsExporting(false);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: user?.currency || 'USD',
    }).format(amount);
  };

  const getMonthName = (month: number) => {
    const months = [
      'January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December'
    ];
    return months[month - 1];
  };

  if (isLoading) {
    return (
      <div className="reports-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading report...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="reports-container">
      {/* Header */}
      <div className="reports-header">
        <div className="reports-header-content">
          <div>
            <h1>Reports</h1>
            <p>Analyze your spending patterns and trends</p>
          </div>
          <div className="reports-actions">
            <Link to="/dashboard" className="btn-secondary">
              ← Back to Dashboard
            </Link>
            <button
              onClick={handleExportCSV}
              disabled={isExporting || !reportData}
              className="btn-secondary"
            >
              {isExporting ? 'Exporting...' : '📊 Export CSV'}
            </button>
            <button
              onClick={handleExportPDF}
              disabled={isExporting || !reportData}
              className="btn-primary"
            >
              {isExporting ? 'Exporting...' : '📄 Export PDF'}
            </button>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="reports-filters">
        <div className="filters-row">
          <div className="filter-group">
            <label htmlFor="report-type" className="filter-label">Report Type</label>
            <select
              id="report-type"
              value={filters.report_type}
              onChange={(e) => handleFilterChange('report_type', e.target.value)}
              className="filter-select"
            >
              <option value="monthly">Monthly Report</option>
              <option value="custom">Custom Date Range</option>
              <option value="overview">Overview</option>
            </select>
          </div>

          {filters.report_type === 'monthly' && (
            <>
              <div className="filter-group">
                <label htmlFor="month" className="filter-label">Month</label>
                <select
                  id="month"
                  value={filters.month}
                  onChange={(e) => handleFilterChange('month', parseInt(e.target.value))}
                  className="filter-select"
                >
                  {Array.from({ length: 12 }, (_, i) => (
                    <option key={i + 1} value={i + 1}>
                      {getMonthName(i + 1)}
                    </option>
                  ))}
                </select>
              </div>

              <div className="filter-group">
                <label htmlFor="year" className="filter-label">Year</label>
                <select
                  id="year"
                  value={filters.year}
                  onChange={(e) => handleFilterChange('year', parseInt(e.target.value))}
                  className="filter-select"
                >
                  {Array.from({ length: 5 }, (_, i) => {
                    const year = new Date().getFullYear() - i;
                    return (
                      <option key={year} value={year}>
                        {year}
                      </option>
                    );
                  })}
                </select>
              </div>
            </>
          )}

          {filters.report_type === 'custom' && (
            <>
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
            </>
          )}

          <div className="filter-actions">
            <button onClick={loadReportData} className="btn-primary">
              Generate Report
            </button>
          </div>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <div className="error-container">
          <p>{error}</p>
          <button onClick={loadReportData} className="btn-primary">
            Retry
          </button>
        </div>
      )}

      {/* Report Content */}
      {reportData && (
        <div className="reports-content">
          {/* Summary Cards */}
          <div className="summary-cards">
            <div className="summary-card">
              <div className="summary-icon">💰</div>
              <div className="summary-content">
                <h3>Total Spent</h3>
                <p className="summary-value">{formatCurrency(reportData.total_amount)}</p>
              </div>
            </div>

            <div className="summary-card">
              <div className="summary-icon">📊</div>
              <div className="summary-content">
                <h3>Total Expenses</h3>
                <p className="summary-value">{reportData.total_expenses}</p>
              </div>
            </div>

            <div className="summary-card">
              <div className="summary-icon">📈</div>
              <div className="summary-content">
                <h3>Average Amount</h3>
                <p className="summary-value">{formatCurrency(reportData.average_amount)}</p>
              </div>
            </div>
          </div>

          {/* Categories Breakdown */}
          {reportData.categories && reportData.categories.length > 0 && (
            <div className="categories-breakdown">
              <h2>Spending by Category</h2>
              <div className="categories-list">
                {reportData.categories.map((category, index) => (
                  <div key={index} className="category-item">
                    <div className="category-info">
                      <span 
                        className="category-color" 
                        style={{ backgroundColor: category.color || '#6b7280' }}
                      ></span>
                      <span className="category-name">{category.category_name}</span>
                    </div>
                    <div className="category-amount">
                      <span className="amount">{formatCurrency(category.total_amount)}</span>
                      <span className="percentage">({category.percentage.toFixed(1)}%)</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Empty State */}
          {(!reportData.categories || reportData.categories.length === 0) && (
            <div className="empty-state">
              <div className="empty-icon">📊</div>
              <h3>No category data available</h3>
              <p>Add some expenses to see spending breakdown by category.</p>
              <Link to="/expenses/new" className="btn-primary">
                Add Your First Expense
              </Link>
            </div>
          )}
        </div>
      )}

      {/* No Data State */}
      {!reportData && !isLoading && !error && (
        <div className="empty-state">
          <div className="empty-icon">📊</div>
          <h3>No report data available</h3>
          <p>Select filters and generate a report to view your spending analysis.</p>
          <button onClick={loadReportData} className="btn-primary">
            Generate Report
          </button>
        </div>
      )}
    </div>
  );
}

