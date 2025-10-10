import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';
import { Pie } from 'react-chartjs-2';
import { Card } from './';

ChartJS.register(ArcElement, Tooltip, Legend);

interface CategoryData {
  category: string;
  total: number;
  percentage: number;
  color: string;
}

interface CategoryPieChartProps {
  data: CategoryData[];
  isLoading?: boolean;
  currency?: string;
}

export default function CategoryPieChart({
  data,
  isLoading = false,
  currency = 'USD',
}: CategoryPieChartProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  };

  if (isLoading) {
    return (
      <Card title="Expenses by Category">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </Card>
    );
  }

  if (data.length === 0) {
    return (
      <Card title="Expenses by Category">
        <div className="flex flex-col items-center justify-center h-64 text-center">
          <svg
            className="h-12 w-12 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z"
            />
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z"
            />
          </svg>
          <p className="mt-2 text-sm text-gray-500">
            No category data available
          </p>
        </div>
      </Card>
    );
  }

  const chartData = {
    labels: data.map((item) => item.category),
    datasets: [
      {
        label: 'Amount',
        data: data.map((item) => item.total),
        backgroundColor: data.map((item) => item.color),
        borderColor: data.map((item) => item.color),
        borderWidth: 1,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: {
          padding: 15,
          usePointStyle: true,
        },
      },
      tooltip: {
        callbacks: {
          label: function (context: any) {
            const label = context.label || '';
            const value = formatCurrency(context.parsed);
            const percentage = data[context.dataIndex]?.percentage || 0;
            return `${label}: ${value} (${percentage.toFixed(1)}%)`;
          },
        },
      },
    },
  };

  return (
    <Card title="Expenses by Category">
      <div className="h-64">
        <Pie data={chartData} options={options} />
      </div>
      <div className="mt-6 space-y-2">
        {data.map((item) => (
          <div
            key={item.category}
            className="flex items-center justify-between text-sm"
          >
            <div className="flex items-center">
              <div
                className="w-3 h-3 rounded-full mr-2"
                style={{ backgroundColor: item.color }}
              ></div>
              <span className="text-gray-700">{item.category}</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="font-medium text-gray-900">
                {formatCurrency(item.total)}
              </span>
              <span className="text-gray-500">
                {item.percentage.toFixed(1)}%
              </span>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

