# Solar Storm Prediction

**Machine Learning Analysis of 275 Years of Solar Activity**

*By Edward Xiong | Diamond Bar High School | Grade 11*

*Journal of High School Science Submission - February 2026*

## Overview

This research project uses machine learning to predict solar storms by analyzing 275 years of sunspot data (1749-2026) and 54,619 solar flare events (1975-2017). The model achieves **89.7% accuracy (R²)** for 1-month predictions and **77.4% accuracy** for 12-month predictions.

## Key Findings

- **Prediction Accuracy**: R² = 0.897 for 1-month ahead sunspot predictions
- **Sunspot-Flare Correlation**: R² = 0.67 between monthly sunspot numbers and flare counts
- **Best Model**: Ridge Regression (simple yet effective)
- **Data Span**: 277 years of observations, 54,619 flare events

## Project Structure

```
SolarStormPrediction/
├── data/                    # Raw data files
│   ├── sunspot_monthly.csv  # SIDC sunspot data (1749-2026)
│   ├── sunspot_daily.csv    # Daily sunspot data
│   └── all_flares_*.txt     # GOES solar flare events
├── src/                     # Python source code
│   ├── data_loader.py       # Data loading utilities
│   ├── models.py            # ML model implementations
│   ├── analysis.py          # Visualization & analysis
│   └── export_data.py       # Data export for web app
├── figures/                 # Generated figures
├── webapp/                  # React web application
├── paper/                   # LaTeX research paper
└── notebooks/               # Jupyter notebooks
```

## Installation

### Python Dependencies

```bash
pip install pandas numpy scikit-learn matplotlib seaborn scipy
```

### Web App

```bash
cd webapp
npm install
npm run dev
```

## Usage

### Run Analysis

```bash
cd src
python data_loader.py    # Test data loading
python models.py         # Train and evaluate ML models
python analysis.py       # Generate all figures
```

### Run Web App

```bash
cd webapp
npm run dev
# Open http://localhost:5173
```

## Results Summary

| Model             | RMSE  | MAE   | R²    |
|-------------------|-------|-------|-------|
| Ridge Regression  | 21.94 | 15.91 | 0.897 |
| Ensemble          | 22.25 | 15.97 | 0.895 |
| Random Forest     | 22.93 | 16.65 | 0.888 |
| Gradient Boosting | 23.44 | 16.96 | 0.883 |
| SVR               | 23.70 | 16.87 | 0.880 |

### Prediction Accuracy by Horizon

| Horizon (months) | R²    |
|------------------|-------|
| 1                | 0.895 |
| 3                | 0.855 |
| 6                | 0.835 |
| 12               | 0.774 |
| 24               | 0.640 |

## Data Sources

- **Sunspot Data**: [SIDC/SILSO](https://www.sidc.be/SILSO/datafiles) - Solar Influences Data Analysis Center
- **Solar Flare Data**: [NOAA NCEI](https://www.ncei.noaa.gov/products/space-weather/legacy-data/solar-flares-events) - GOES X-ray sensor reports

## Interactive Web App

The project includes an interactive web application for exploring:
- 275 years of sunspot history
- Solar flare distribution by class
- Solar cycle analysis
- ML model predictions and feature importance

## Research Paper

The full research paper is available in LaTeX format: `paper/solar_storm_prediction.tex`

## License

MIT License - Free to use for educational and research purposes.

## Acknowledgments

- Solar Influences Data Analysis Center (SIDC) for sunspot data
- NOAA for GOES solar flare event records
- Diamond Bar High School
