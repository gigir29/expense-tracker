import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { Card } from './';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

interface MonthComparisonData {
  month: string;
  current_total: number;
  previous_total: number;
  difference: number;
  percentage_change: number;
}

interface MonthComparisonChartProps {
  data: MonthComparisonData[];
  currency?: string;
}

export default function MonthComparisonChart({
  data,
  currency = 'USD',
}: MonthComparisonChartProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
    }).format(amount);
  };

  const chartData = {
    labels: data.map((item) => item.month),
    datasets: [
      {
        label: 'Current Period',
        data: data.map((item) => item.current_total),
        backgroundColor: 'rgba(99, 102, 241, 0.8)',
        borderColor: 'rgb(99, 102, 241)',
        borderWidth: 1,
      },
      {
        label: 'Previous Period',
        data: data.map((item) => item.previous_total),
        backgroundColor: 'rgba(156, 163, 175, 0.8)',
        borderColor: 'rgb(156, 163, 175)',
        borderWidth: 1,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
      },
      tooltip: {
        callbacks: {
          label: function (context: any) {
            const label = context.dataset.label || '';
            const value = formatCurrency(context.parsed.y);
            return `${label}: ${value}`;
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
    <Card title="Month-over-Month Comparison">
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
      <div className="mt-6 space-y-3">
        {data.map((item) => (
          <div
            key={item.month}
            className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
          >
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-900">{item.month}</p>
              <p className="text-xs text-gray-500 mt-1">
                Change: {formatCurrency(Math.abs(item.difference))}
              </p>
            </div>
            <div className="flex items-center space-x-3">
              <div
                className={`flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${
                  (() => {
                    if (item.percentage_change > 0) return 'bg-red-100 text-red-800';
                    if (item.percentage_change < 0) return 'bg-green-100 text-green-800';
                    return 'bg-gray-100 text-gray-800';
                  })()
                }`}
              >
                {item.percentage_change > 0 && '↑'}
                {item.percentage_change < 0 && '↓'}
                {item.percentage_change === 0 && '→'}
                {Math.abs(item.percentage_change).toFixed(1)}%
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

