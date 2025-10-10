import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { Card } from './';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

interface MonthlyData {
  month: string;
  total: number;
  expenses_count: number;
}

interface MonthlyTrendChartProps {
  data: MonthlyData[];
  isLoading?: boolean;
  currency?: string;
}

export default function MonthlyTrendChart({
  data,
  isLoading = false,
  currency = 'USD',
}: MonthlyTrendChartProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  };

  if (isLoading) {
    return (
      <Card title="Monthly Spending Trend">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </Card>
    );
  }

  if (data.length === 0) {
    return (
      <Card title="Monthly Spending Trend">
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
              d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z"
            />
          </svg>
          <p className="mt-2 text-sm text-gray-500">
            No monthly data available
          </p>
        </div>
      </Card>
    );
  }

  const chartData = {
    labels: data.map((item) => item.month),
    datasets: [
      {
        label: 'Total Spent',
        data: data.map((item) => item.total),
        borderColor: 'rgb(99, 102, 241)',
        backgroundColor: 'rgba(99, 102, 241, 0.1)',
        tension: 0.4,
        fill: true,
        pointRadius: 4,
        pointHoverRadius: 6,
        pointBackgroundColor: 'rgb(99, 102, 241)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        callbacks: {
          label: function (context: any) {
            const value = formatCurrency(context.parsed.y);
            const count = data[context.dataIndex]?.expenses_count || 0;
            return [
              `Total: ${value}`,
              `Expenses: ${count}`,
            ];
          },
        },
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          callback: function (value: any) {
            return formatCurrency(value);
          },
        },
        grid: {
          color: 'rgba(0, 0, 0, 0.05)',
        },
      },
      x: {
        grid: {
          display: false,
        },
      },
    },
  };

  return (
    <Card title="Monthly Spending Trend">
      <div className="h-64">
        <Line data={chartData} options={options} />
      </div>
      <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-4">
        {data.slice(-4).map((item) => (
          <div key={item.month} className="text-center">
            <p className="text-xs text-gray-500 mb-1">{item.month}</p>
            <p className="text-sm font-semibold text-gray-900">
              {formatCurrency(item.total)}
            </p>
            <p className="text-xs text-gray-500 mt-1">
              {item.expenses_count} {item.expenses_count === 1 ? 'expense' : 'expenses'}
            </p>
          </div>
        ))}
      </div>
    </Card>
  );
}

