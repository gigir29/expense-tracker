import { format } from 'date-fns';
import { Card } from './';

interface MonthlyReportData {
  month: number;
  year: number;
  total_amount: number;
  total_expenses: number;
  average_expense: number;
  categories_breakdown: Array<{
    category_name: string;
    total_amount: number;
    percentage: number;
    color: string;
  }>;
  payment_methods_breakdown: Array<{
    payment_method: string;
    total_amount: number;
    percentage: number;
  }>;
}

interface MonthlyReportCardProps {
  data: MonthlyReportData;
  currency?: string;
}

export default function MonthlyReportCard({
  data,
  currency = 'USD',
}: MonthlyReportCardProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  };

  const monthName = format(new Date(data.year, data.month - 1), 'MMMM yyyy');

  return (
    <Card title={`Report for ${monthName}`}>
      <div className="space-y-6">
        {/* Summary Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-blue-50 rounded-lg p-4">
            <p className="text-sm font-medium text-blue-600">Total Spent</p>
            <p className="text-2xl font-bold text-blue-900 mt-1">
              {formatCurrency(data.total_amount)}
            </p>
          </div>
          <div className="bg-green-50 rounded-lg p-4">
            <p className="text-sm font-medium text-green-600">Total Expenses</p>
            <p className="text-2xl font-bold text-green-900 mt-1">
              {data.total_expenses}
            </p>
          </div>
          <div className="bg-purple-50 rounded-lg p-4">
            <p className="text-sm font-medium text-purple-600">Average</p>
            <p className="text-2xl font-bold text-purple-900 mt-1">
              {formatCurrency(data.average_expense)}
            </p>
          </div>
        </div>

        {/* Categories Breakdown */}
        <div>
          <h3 className="text-sm font-semibold text-gray-900 mb-3">
            By Category
          </h3>
          <div className="space-y-2">
            {data.categories_breakdown.map((cat) => (
              <div key={cat.category_name} className="flex items-center">
                <div
                  className="w-3 h-3 rounded-full mr-3 flex-shrink-0"
                  style={{ backgroundColor: cat.color }}
                ></div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-700 truncate">
                    {cat.category_name}
                  </p>
                </div>
                <div className="flex items-center space-x-3 ml-4">
                  <p className="text-sm font-semibold text-gray-900">
                    {formatCurrency(cat.total_amount)}
                  </p>
                  <p className="text-sm text-gray-500 w-12 text-right">
                    {cat.percentage.toFixed(1)}%
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Payment Methods Breakdown */}
        <div>
          <h3 className="text-sm font-semibold text-gray-900 mb-3">
            By Payment Method
          </h3>
          <div className="space-y-2">
            {data.payment_methods_breakdown.map((method) => (
              <div key={method.payment_method} className="flex items-center justify-between">
                <p className="text-sm font-medium text-gray-700">
                  {method.payment_method}
                </p>
                <div className="flex items-center space-x-3">
                  <p className="text-sm font-semibold text-gray-900">
                    {formatCurrency(method.total_amount)}
                  </p>
                  <p className="text-sm text-gray-500 w-12 text-right">
                    {method.percentage.toFixed(1)}%
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Card>
  );
}

