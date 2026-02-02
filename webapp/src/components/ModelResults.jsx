import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import { Line, Bar } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
)

export default function ModelResults() {
  // Model performance data
  const models = [
    { name: 'Ridge Regression', rmse: 21.94, r2: 0.897, mae: 15.91 },
    { name: 'Ensemble', rmse: 22.25, r2: 0.895, mae: 15.97 },
    { name: 'Random Forest', rmse: 22.93, r2: 0.888, mae: 16.65 },
    { name: 'Gradient Boosting', rmse: 23.44, r2: 0.883, mae: 16.96 },
    { name: 'SVR', rmse: 23.70, r2: 0.880, mae: 16.87 }
  ]

  // Horizon analysis data
  const horizons = [
    { months: 1, r2: 0.895 },
    { months: 3, r2: 0.855 },
    { months: 6, r2: 0.835 },
    { months: 12, r2: 0.774 },
    { months: 24, r2: 0.640 }
  ]

  // Feature importance data
  const features = [
    { name: 'Current SSN', importance: 0.43 },
    { name: '3-month avg', importance: 0.39 },
    { name: '3-month max', importance: 0.05 },
    { name: '6-month avg', importance: 0.01 },
    { name: '36-month lag', importance: 0.008 }
  ]

  const modelChartData = {
    labels: models.map(m => m.name),
    datasets: [
      {
        label: 'R² Score',
        data: models.map(m => m.r2),
        backgroundColor: 'rgba(54, 162, 235, 0.8)',
        borderColor: 'rgb(54, 162, 235)',
        borderWidth: 1,
      }
    ]
  }

  const horizonChartData = {
    labels: horizons.map(h => `${h.months} month${h.months > 1 ? 's' : ''}`),
    datasets: [
      {
        label: 'R² Score',
        data: horizons.map(h => h.r2),
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        tension: 0.3,
        fill: true,
        pointRadius: 6,
        pointHoverRadius: 8,
      }
    ]
  }

  const featureChartData = {
    labels: features.map(f => f.name),
    datasets: [
      {
        label: 'Importance',
        data: features.map(f => f.importance),
        backgroundColor: 'rgba(153, 102, 255, 0.8)',
        borderColor: 'rgb(153, 102, 255)',
        borderWidth: 1,
      }
    ]
  }

  return (
    <div className="chart-container">
      <div className="model-grid">
        <div className="chart-card">
          <h4>Model Comparison (1-Month Prediction)</h4>
          <div style={{ height: '250px' }}>
            <Bar
              data={modelChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: { legend: { display: false } },
                scales: {
                  x: { min: 0.85, max: 0.92, title: { display: true, text: 'R² Score' } }
                }
              }}
            />
          </div>
        </div>

        <div className="chart-card">
          <h4>Prediction Accuracy vs. Forecast Horizon</h4>
          <div style={{ height: '250px' }}>
            <Line
              data={horizonChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                  y: { min: 0.5, max: 1.0, title: { display: true, text: 'R² Score' } },
                  x: { title: { display: true, text: 'Prediction Horizon' } }
                }
              }}
            />
          </div>
        </div>
      </div>

      <div className="model-grid">
        <div className="chart-card">
          <h4>Top Feature Importance</h4>
          <div style={{ height: '200px' }}>
            <Bar
              data={featureChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: { legend: { display: false } },
                scales: {
                  x: { min: 0, max: 0.5, title: { display: true, text: 'Importance' } }
                }
              }}
            />
          </div>
        </div>

        <div className="chart-card methodology">
          <h4>Methodology</h4>
          <ul>
            <li><strong>Data:</strong> 275 years of sunspot observations (1749-2026)</li>
            <li><strong>Features:</strong> 30 engineered features including lags, rolling stats, and cycle position</li>
            <li><strong>Training:</strong> 80% train / 20% test split (time-ordered)</li>
            <li><strong>Validation:</strong> 5-fold time series cross-validation</li>
            <li><strong>Models:</strong> Random Forest, Gradient Boosting, Ridge Regression, SVR</li>
            <li><strong>Ensemble:</strong> Average of all model predictions</li>
          </ul>
        </div>
      </div>

      <div className="results-summary">
        <h4>Key Findings</h4>
        <div className="finding-cards">
          <div className="finding-card">
            <span className="finding-number">89.7%</span>
            <span className="finding-label">1-Month Prediction Accuracy (R²)</span>
          </div>
          <div className="finding-card">
            <span className="finding-number">77.4%</span>
            <span className="finding-label">12-Month Prediction Accuracy (R²)</span>
          </div>
          <div className="finding-card">
            <span className="finding-number">0.67</span>
            <span className="finding-label">SSN-Flare Correlation (R²)</span>
          </div>
        </div>
      </div>
    </div>
  )
}
