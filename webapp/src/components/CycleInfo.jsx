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
import cycleData from '../data/cycles.json'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

export default function CycleInfo() {
  const completedCycles = cycleData.filter(c => c.max !== null)

  const chartData = useMemo(() => {
    return {
      labels: completedCycles.map(c => `Cycle ${c.number}`),
      datasets: [
        {
          label: 'Peak Sunspot Number',
          data: completedCycles.map(c => c.max),
          backgroundColor: completedCycles.map(c =>
            c.max > 200 ? 'rgba(244, 67, 54, 0.8)' :
            c.max > 150 ? 'rgba(255, 152, 0, 0.8)' :
            'rgba(76, 175, 80, 0.8)'
          ),
          borderColor: completedCycles.map(c =>
            c.max > 200 ? 'rgb(244, 67, 54)' :
            c.max > 150 ? 'rgb(255, 152, 0)' :
            'rgb(76, 175, 80)'
          ),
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
        display: false
      },
      title: {
        display: true,
        text: 'Solar Cycle Maximum Intensities',
        font: { size: 16 }
      }
    },
    scales: {
      x: {
        title: {
          display: true,
          text: 'Solar Cycle'
        },
        ticks: {
          maxRotation: 45,
          minRotation: 45
        }
      },
      y: {
        title: {
          display: true,
          text: 'Peak Sunspot Number'
        },
        beginAtZero: true
      }
    }
  }

  // Calculate statistics
  const avgCycleLength = completedCycles.reduce((sum, c) => sum + (c.end - c.start), 0) / completedCycles.length
  const strongestCycle = completedCycles.reduce((max, c) => c.max > max.max ? c : max, completedCycles[0])
  const weakestCycle = completedCycles.reduce((min, c) => c.max < min.max ? c : min, completedCycles[0])
  const currentCycle = cycleData.find(c => c.number === 25)

  return (
    <div className="chart-container">
      <div className="chart-wrapper" style={{ height: '350px' }}>
        <Bar data={chartData} options={options} />
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h4>Total Cycles</h4>
          <p className="stat-value">{cycleData.length}</p>
          <p className="stat-label">recorded since 1755</p>
        </div>
        <div className="stat-card">
          <h4>Average Length</h4>
          <p className="stat-value">{avgCycleLength.toFixed(1)}</p>
          <p className="stat-label">years per cycle</p>
        </div>
        <div className="stat-card danger">
          <h4>Strongest Cycle</h4>
          <p className="stat-value">#{strongestCycle.number}</p>
          <p className="stat-label">max: {strongestCycle.max}</p>
        </div>
        <div className="stat-card">
          <h4>Current Cycle</h4>
          <p className="stat-value">#{currentCycle.number}</p>
          <p className="stat-label">started {currentCycle.start}</p>
        </div>
      </div>

      <div className="cycle-table">
        <h4>Recent Solar Cycles (20-25)</h4>
        <table>
          <thead>
            <tr>
              <th>Cycle</th>
              <th>Start</th>
              <th>End</th>
              <th>Length</th>
              <th>Peak SSN</th>
              <th>Intensity</th>
            </tr>
          </thead>
          <tbody>
            {cycleData.slice(-6).map(cycle => (
              <tr key={cycle.number}>
                <td>Cycle {cycle.number}</td>
                <td>{cycle.start}</td>
                <td>{cycle.end || 'Ongoing'}</td>
                <td>{cycle.end ? cycle.end - cycle.start : '-'} years</td>
                <td>{cycle.max || 'TBD'}</td>
                <td>
                  <span className={`intensity-badge ${
                    cycle.max > 200 ? 'high' :
                    cycle.max > 150 ? 'medium' :
                    cycle.max ? 'low' : 'unknown'
                  }`}>
                    {cycle.max > 200 ? 'Strong' :
                     cycle.max > 150 ? 'Moderate' :
                     cycle.max ? 'Weak' : 'Unknown'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
