import { useState } from 'react'
import SunspotChart from './components/SunspotChart'
import FlareChart from './components/FlareChart'
import CycleInfo from './components/CycleInfo'
import ModelResults from './components/ModelResults'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('sunspots')

  return (
    <div className="app">
      <header className="header">
        <h1>Solar Storm Prediction</h1>
        <p className="subtitle">
          Machine Learning Analysis of 275 Years of Solar Activity
        </p>
        <p className="author">
          By Edward Xiong | Diamond Bar High School | 11th Grade
        </p>
      </header>

      <nav className="nav">
        <button
          className={activeTab === 'sunspots' ? 'active' : ''}
          onClick={() => setActiveTab('sunspots')}
        >
          Sunspot History
        </button>
        <button
          className={activeTab === 'flares' ? 'active' : ''}
          onClick={() => setActiveTab('flares')}
        >
          Solar Flares
        </button>
        <button
          className={activeTab === 'cycles' ? 'active' : ''}
          onClick={() => setActiveTab('cycles')}
        >
          Solar Cycles
        </button>
        <button
          className={activeTab === 'model' ? 'active' : ''}
          onClick={() => setActiveTab('model')}
        >
          ML Predictions
        </button>
      </nav>

      <main className="main">
        {activeTab === 'sunspots' && (
          <section className="section">
            <h2>275 Years of Sunspot Observations</h2>
            <p>
              Sunspots are temporary dark spots on the Sun's surface caused by
              magnetic field concentrations. They have been continuously observed
              since 1749, making this the longest scientific dataset in history.
            </p>
            <SunspotChart />
          </section>
        )}

        {activeTab === 'flares' && (
          <section className="section">
            <h2>Solar Flare Activity (1975-2017)</h2>
            <p>
              Solar flares are sudden releases of energy from the Sun. They are
              classified as C (minor), M (moderate), or X (major) class based on
              their X-ray intensity. Major flares can disrupt communications and
              power grids on Earth.
            </p>
            <FlareChart />
          </section>
        )}

        {activeTab === 'cycles' && (
          <section className="section">
            <h2>The 11-Year Solar Cycle</h2>
            <p>
              The Sun goes through a roughly 11-year cycle of activity, alternating
              between solar maximum (high sunspot counts) and solar minimum (low
              activity). We are currently in Solar Cycle 25, which began in 2019.
            </p>
            <CycleInfo />
          </section>
        )}

        {activeTab === 'model' && (
          <section className="section">
            <h2>Machine Learning Predictions</h2>
            <p>
              Using an ensemble of machine learning models (Random Forest, Gradient
              Boosting, Ridge Regression, and SVR), we can predict future sunspot
              numbers with high accuracy. Our model achieves R² = 0.90 for 1-month
              predictions.
            </p>
            <ModelResults />
          </section>
        )}
      </main>

      <footer className="footer">
        <p>
          Data sources: SIDC/SILSO (Sunspot Index and Long-term Solar Observations),
          NOAA GOES (Geostationary Operational Environmental Satellites)
        </p>
        <p>
          Journal of High School Science Submission | 2026
        </p>
      </footer>
    </div>
  )
}

export default App
