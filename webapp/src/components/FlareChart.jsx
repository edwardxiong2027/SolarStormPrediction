import { useMemo } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import { Bar } from 'react-chartjs-2'
import flareData from '../data/flares.json'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

export default function FlareChart() {
  const chartData = useMemo(() => {
    return {
      labels: flareData.map(d => d.year),
      datasets: [
        {
          label: 'X-class (Major)',
          data: flareData.map(d => d.x_class),
          backgroundColor: 'rgba(244, 67, 54, 0.8)',
          borderColor: 'rgb(244, 67, 54)',
          borderWidth: 1,
        },
        {
          label: 'M-class (Moderate)',
          data: flareData.map(d => d.m_class),
          backgroundColor: 'rgba(255, 152, 0, 0.8)',
          borderColor: 'rgb(255, 152, 0)',
          borderWidth: 1,
        },
        {
          label: 'C-class (Minor)',
          data: flareData.map(d => d.c_class),
          backgroundColor: 'rgba(76, 175, 80, 0.8)',
          borderColor: 'rgb(76, 175, 80)',
          borderWidth: 1,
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
        text: 'Solar Flares by Year and Class',
        font: { size: 16 }
      }
    },
    scales: {
      x: {
        stacked: true,
        title: {
          display: true,
          text: 'Year'
        }
      },
      y: {
        stacked: true,
        title: {
          display: true,
          text: 'Number of Flares'
        },
        beginAtZero: true
      }
    }
  }

  // Calculate statistics
  const totalFlares = flareData.reduce((sum, d) => sum + d.total, 0)
  const totalX = flareData.reduce((sum, d) => sum + d.x_class, 0)
  const totalM = flareData.reduce((sum, d) => sum + d.m_class, 0)
  const totalC = flareData.reduce((sum, d) => sum + d.c_class, 0)
  const peakYear = flareData.reduce((max, d) => d.total > max.total ? d : max, flareData[0])

  return (
    <div className="chart-container">
      <div className="chart-wrapper" style={{ height: '400px' }}>
        <Bar data={chartData} options={options} />
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h4>Total Flares</h4>
          <p className="stat-value">{totalFlares.toLocaleString()}</p>
          <p className="stat-label">1975-2017</p>
        </div>
        <div className="stat-card danger">
          <h4>X-class Events</h4>
          <p className="stat-value">{totalX}</p>
          <p className="stat-label">major flares</p>
        </div>
        <div className="stat-card warning">
          <h4>M-class Events</h4>
          <p className="stat-value">{totalM.toLocaleString()}</p>
          <p className="stat-label">moderate flares</p>
        </div>
        <div className="stat-card">
          <h4>Peak Year</h4>
          <p className="stat-value">{peakYear.year}</p>
          <p className="stat-label">{peakYear.total.toLocaleString()} flares</p>
        </div>
      </div>

      <div className="info-box">
        <h4>What are Solar Flares?</h4>
        <ul>
          <li><strong>C-class:</strong> Minor flares with minimal Earth impact</li>
          <li><strong>M-class:</strong> Moderate flares that can cause brief radio blackouts</li>
          <li><strong>X-class:</strong> Major flares that can disrupt satellites, GPS, and power grids</li>
        </ul>
      </div>
    </div>
  )
}
