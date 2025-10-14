import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  ReportFilters,
  MonthlyReportCard,
  MonthComparisonChart,
  CategoryPieChart,
  Button,
  Card,
} from '../components';
import reportService from '../services/reports';
import type { ReportFilterValues } from '../components/ReportFilters';

export default function Reports() {
  const { user } = useAuth();
  const [filters, setFilters] = useState<ReportFilterValues>({
    report_type: 'monthly',
    month: new Date().getMonth() + 1,
    year: new Date().getFullYear(),
  });

  const [monthlyReport, setMonthlyReport] = useState<any>(null);
  const [categoryData, setCategoryData] = useState<any[]>([]);
  const [comparison, setComparison] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isExporting, setIsExporting] = useState(false);

  useEffect(() => {
    loadReportData();
  }, []);

  const loadReportData = async (customFilters?: ReportFilterValues) => {
    setIsLoading(true);
    setError(null);
    const activeFilters = customFilters || filters;

    try {
      if (activeFilters.report_type === 'monthly' && activeFilters.month && activeFilters.year) {
        // Load monthly report
        const [reportRes, categoryRes] = await Promise.all([
          reportService.getMonthlyReport(activeFilters.month, activeFilters.year),
          reportService.getCategoryAnalysis(activeFilters.month, activeFilters.year),
        ]);

        setMonthlyReport(reportRes);

        if (categoryRes.categories) {
          const transformedCategories = categoryRes.categories.map((cat: any) => ({
            category: cat.category_name,
            total: cat.total_amount,
            percentage: cat.percentage,
            color: cat.color || '#6366f1',
          }));
          setCategoryData(transformedCategories);
        }
      } else if (activeFilters.report_type === 'custom' && activeFilters.date_from && activeFilters.date_to) {
        // Load custom date range report
        const statsRes = await reportService.getSpendingStatistics(
          activeFilters.date_from,
          activeFilters.date_to
        );
        setMonthlyReport(statsRes);

        // Get category analysis for the same period
        const categoryRes = await reportService.getCategoryAnalysis();
        if (categoryRes.categories) {
          const transformedCategories = categoryRes.categories.map((cat: any) => ({
            category: cat.category_name,
            total: cat.total_amount,
            percentage: cat.percentage,
            color: cat.color || '#6366f1',
          }));
          setCategoryData(transformedCategories);
        }
      } else if (activeFilters.report_type === 'comparison') {
        // Load comparison data (last 6 months)
        const months = [];
        const now = new Date();
        for (let i = 5; i >= 0; i--) {
          const date = new Date(now.getFullYear(), now.getMonth() - i, 1);
          
          // Using mock data for demonstration
          // In production, this should fetch actual monthly totals from the API
          months.push({
            month: date.toLocaleDateString('en-US', { month: 'short', year: '2-digit' }),
            current_total: Math.random() * 2000 + 1000,
            previous_total: Math.random() * 2000 + 1000,
            difference: 0,
            percentage_change: 0,
          });
        }

        // Calculate differences and percentage changes
        months.forEach((month) => {
          month.difference = month.current_total - month.previous_total;
          month.percentage_change = month.previous_total > 0
            ? ((month.difference / month.previous_total) * 100)
            : 0;
        });

        setComparison(months);
      }
    } catch (err) {
      console.error('Failed to load report data:', err);
      setError('Failed to load report. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFilterChange = (newFilters: ReportFilterValues) => {
    setFilters(newFilters);
    loadReportData(newFilters);
  };

  const handleExportCSV = async () => {
    setIsExporting(true);
    try {
      const params: any = {};
      
      if (filters.report_type === 'monthly' && filters.month && filters.year) {
        // For monthly, calculate date range
        const startDate = new Date(filters.year, filters.month - 1, 1);
        const endDate = new Date(filters.year, filters.month, 0);
        params.date_from = startDate.toISOString().split('T')[0];
        params.date_to = endDate.toISOString().split('T')[0];
      } else if (filters.report_type === 'custom') {
        params.date_from = filters.date_from;
        params.date_to = filters.date_to;
      }

      const blob = await reportService.exportCsv(params);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `expenses-report-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Failed to export CSV:', error);
      setError('Failed to export CSV. Please try again.');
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

      const blob = await reportService.exportPdf(params);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `expenses-report-${new Date().toISOString().split('T')[0]}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Failed to export PDF:', error);
      setError('Failed to export PDF. Please try again.');
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
              <p className="text-sm text-gray-500 mt-1">
                Analyze your spending patterns and trends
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
                variant="secondary"
                onClick={handleExportCSV}
                isLoading={isExporting}
                disabled={!monthlyReport}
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
                    d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
                Export CSV
              </Button>
              <Button
                variant="primary"
                onClick={handleExportPDF}
                isLoading={isExporting}
                disabled={!monthlyReport}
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
                    d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"
                  />
                </svg>
                Export PDF
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Filters */}
        <ReportFilters onFilterChange={handleFilterChange} isLoading={isLoading} />

        {/* Error State */}
        {error && (
          <Card className="mb-6">
            <div className="text-center py-4">
              <p className="text-red-600">{error}</p>
              <Button
                variant="primary"
                size="sm"
                onClick={() => loadReportData()}
                className="mt-4"
              >
                Retry
              </Button>
            </div>
          </Card>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mb-4"></div>
              <p className="text-gray-600">Loading report...</p>
            </div>
          </div>
        )}

        {/* Report Content */}
        {!isLoading && !error && (
          <>
            {/* Monthly Report */}
            {filters.report_type === 'monthly' && monthlyReport && (
              <div className="space-y-6">
                <MonthlyReportCard data={monthlyReport} currency={user?.currency} />
                
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <CategoryPieChart
                    data={categoryData}
                    currency={user?.currency}
                  />
                </div>
              </div>
            )}

            {/* Custom Date Range Report */}
            {filters.report_type === 'custom' && monthlyReport && (
              <div className="space-y-6">
                <Card title="Custom Period Report">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-blue-50 rounded-lg p-4">
                      <p className="text-sm font-medium text-blue-600">Total Spent</p>
                      <p className="text-2xl font-bold text-blue-900 mt-1">
                        {new Intl.NumberFormat('en-US', {
                          style: 'currency',
                          currency: user?.currency || 'USD',
                        }).format(monthlyReport.total_amount || 0)}
                      </p>
                    </div>
                    <div className="bg-green-50 rounded-lg p-4">
                      <p className="text-sm font-medium text-green-600">Total Expenses</p>
                      <p className="text-2xl font-bold text-green-900 mt-1">
                        {monthlyReport.total_expenses || 0}
                      </p>
                    </div>
                    <div className="bg-purple-50 rounded-lg p-4">
                      <p className="text-sm font-medium text-purple-600">Average</p>
                      <p className="text-2xl font-bold text-purple-900 mt-1">
                        {new Intl.NumberFormat('en-US', {
                          style: 'currency',
                          currency: user?.currency || 'USD',
                        }).format(monthlyReport.average_expense || 0)}
                      </p>
                    </div>
                  </div>
                </Card>
                
                <CategoryPieChart
                  data={categoryData}
                  currency={user?.currency}
                />
              </div>
            )}

            {/* Comparison Report */}
            {filters.report_type === 'comparison' && comparison.length > 0 && (
              <MonthComparisonChart data={comparison} currency={user?.currency} />
            )}

            {/* Empty State */}
            {!monthlyReport && !comparison.length && filters.report_type !== 'comparison' && (
              <Card>
                <div className="text-center py-12">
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
                      d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                  </svg>
                  <h3 className="mt-2 text-sm font-medium text-gray-900">
                    No report data available
                  </h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Select filters and generate a report to view your spending analysis.
                  </p>
                </div>
              </Card>
            )}
          </>
        )}
      </main>
    </div>
  );
}

