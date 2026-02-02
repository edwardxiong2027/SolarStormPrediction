import { useMemo } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { Line } from 'react-chartjs-2'
import sunspotData from '../data/sunspots.json'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

export default function SunspotChart() {
  const chartData = useMemo(() => {
    // Sample data for performance (every 6 months)
    const sampled = sunspotData.filter((_, i) => i % 6 === 0)

    return {
      labels: sampled.map(d => d.year),
      datasets: [
        {
          label: 'Monthly Sunspot Number',
          data: sampled.map(d => d.ssn),
          borderColor: 'rgb(255, 159, 64)',
          backgroundColor: 'rgba(255, 159, 64, 0.3)',
          fill: true,
          tension: 0.1,
          pointRadius: 0,
          borderWidth: 1.5,
        }
      ]
    }
  }, [])

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Sunspot Numbers (1749-2026)',
        font: { size: 16 }
      },
      tooltip: {
        callbacks: {
          label: (context) => `SSN: ${context.raw?.toFixed(1) || 'N/A'}`
        }
      }
    },
    scales: {
      x: {
        title: {
          display: true,
          text: 'Year'
        },
        ticks: {
          maxTicksLimit: 15
        }
      },
      y: {
        title: {
          display: true,
          text: 'Sunspot Number'
        },
        beginAtZero: true
      }
    }
  }

  // Calculate statistics
  const validData = sunspotData.filter(d => d.ssn !== null && d.ssn >= 0)
  const maxSSN = Math.max(...validData.map(d => d.ssn))
  const avgSSN = validData.reduce((sum, d) => sum + d.ssn, 0) / validData.length
  const maxRecord = validData.find(d => d.ssn === maxSSN)

  return (
    <div className="chart-container">
      <div className="chart-wrapper" style={{ height: '400px' }}>
        <Line data={chartData} options={options} />
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h4>Total Records</h4>
          <p className="stat-value">{sunspotData.length.toLocaleString()}</p>
          <p className="stat-label">months of data</p>
        </div>
        <div className="stat-card">
          <h4>Record Maximum</h4>
          <p className="stat-value">{maxSSN.toFixed(1)}</p>
          <p className="stat-label">{maxRecord?.year}-{maxRecord?.month}</p>
        </div>
        <div className="stat-card">
          <h4>Average SSN</h4>
          <p className="stat-value">{avgSSN.toFixed(1)}</p>
          <p className="stat-label">all-time average</p>
        </div>
        <div className="stat-card">
          <h4>Data Span</h4>
          <p className="stat-value">277</p>
          <p className="stat-label">years of observations</p>
        </div>
      </div>
    </div>
  )
}
