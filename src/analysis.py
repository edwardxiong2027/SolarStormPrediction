"""
Exploratory Data Analysis and Visualization for Solar Storm Prediction
Author: Edward Xiong
Diamond Bar High School

Generates all figures for the research paper.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
from scipy import stats
from scipy.signal import find_peaks
from data_loader import load_sunspot_monthly, load_solar_flares, merge_sunspot_flare_data

FIGURES_DIR = Path(__file__).parent.parent / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 12


def plot_sunspot_history():
    """Plot the complete 275-year sunspot record"""
    df = load_sunspot_monthly()

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.fill_between(df['date'], df['ssn'], alpha=0.7, color='orange')
    ax.plot(df['date'], df['ssn'], color='darkorange', linewidth=0.5, alpha=0.8)

    # Mark solar cycles
    ax.set_xlabel('Year', fontsize=14)
    ax.set_ylabel('Monthly Sunspot Number', fontsize=14)
    ax.set_title('275 Years of Solar Activity: Monthly Sunspot Numbers (1749-2026)', fontsize=16, fontweight='bold')
    ax.set_xlim(df['date'].min(), df['date'].max())
    ax.set_ylim(0, df['ssn'].max() * 1.1)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig1_sunspot_history.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig1_sunspot_history.png")


def plot_solar_cycles():
    """Identify and analyze solar cycles"""
    df = load_sunspot_monthly()

    # Smooth data for cycle detection
    df['ssn_smooth'] = df['ssn'].rolling(window=13, center=True).mean()

    # Find peaks (solar maxima)
    peaks, properties = find_peaks(df['ssn_smooth'].dropna().values, distance=80, prominence=30)

    # Find troughs (solar minima)
    inverted = -df['ssn_smooth'].dropna().values
    troughs, _ = find_peaks(inverted, distance=80, prominence=10)

    # Recent 5 cycles for detailed view
    recent_df = df[df['date'] >= '1970-01-01'].copy()
    recent_df['ssn_smooth'] = recent_df['ssn'].rolling(window=13, center=True).mean()

    fig, axes = plt.subplots(2, 1, figsize=(14, 10))

    # Full history with cycle numbers
    ax1 = axes[0]
    ax1.fill_between(df['date'], df['ssn'], alpha=0.3, color='orange')
    ax1.plot(df['date'], df['ssn_smooth'], color='red', linewidth=2, label='13-month smoothed')

    ax1.set_xlabel('Year', fontsize=12)
    ax1.set_ylabel('Sunspot Number', fontsize=12)
    ax1.set_title('Solar Cycles Over 275 Years', fontsize=14, fontweight='bold')
    ax1.legend()

    # Recent cycles with annotations
    ax2 = axes[1]
    ax2.fill_between(recent_df['date'], recent_df['ssn'], alpha=0.3, color='blue')
    ax2.plot(recent_df['date'], recent_df['ssn_smooth'], color='navy', linewidth=2)

    # Annotate cycles 20-25
    cycle_info = [
        ('Cycle 20', 1970, 1976),
        ('Cycle 21', 1976, 1986),
        ('Cycle 22', 1986, 1996),
        ('Cycle 23', 1996, 2008),
        ('Cycle 24', 2008, 2019),
        ('Cycle 25', 2019, 2026),
    ]

    for name, start, end in cycle_info:
        mid = (start + end) / 2
        ax2.axvline(pd.Timestamp(f'{start}-01-01'), color='gray', linestyle='--', alpha=0.5)
        ax2.text(pd.Timestamp(f'{int(mid)}-06-01'), ax2.get_ylim()[1] * 0.9, name,
                ha='center', fontsize=10, fontweight='bold')

    ax2.set_xlabel('Year', fontsize=12)
    ax2.set_ylabel('Sunspot Number', fontsize=12)
    ax2.set_title('Recent Solar Cycles (20-25)', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig2_solar_cycles.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig2_solar_cycles.png")


def plot_flare_distribution():
    """Analyze solar flare class distribution"""
    flares = load_solar_flares()

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # Distribution by class
    class_counts = flares['class'].value_counts().sort_index()
    colors = {'C': '#4CAF50', 'M': '#FF9800', 'X': '#F44336'}
    ax1 = axes[0]
    bars = ax1.bar(class_counts.index, class_counts.values,
                   color=[colors[c] for c in class_counts.index])
    ax1.set_xlabel('Flare Class', fontsize=12)
    ax1.set_ylabel('Number of Events', fontsize=12)
    ax1.set_title('Solar Flare Distribution by Class', fontsize=14, fontweight='bold')
    for bar, val in zip(bars, class_counts.values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100,
                f'{val:,}', ha='center', va='bottom', fontweight='bold')

    # Intensity distribution within classes
    ax2 = axes[1]
    for cls, color in colors.items():
        subset = flares[flares['class'] == cls]['intensity']
        ax2.hist(subset, bins=20, alpha=0.6, label=f'{cls}-class', color=color)
    ax2.set_xlabel('Intensity (within class)', fontsize=12)
    ax2.set_ylabel('Frequency', fontsize=12)
    ax2.set_title('Intensity Distribution by Class', fontsize=14, fontweight='bold')
    ax2.legend()

    # Flares per year
    flares['year'] = flares['date'].dt.year
    yearly = flares.groupby(['year', 'class']).size().unstack(fill_value=0)
    ax3 = axes[2]
    yearly.plot(kind='bar', stacked=True, ax=ax3, color=[colors['C'], colors['M'], colors['X']],
                width=0.8, legend=True)
    ax3.set_xlabel('Year', fontsize=12)
    ax3.set_ylabel('Number of Flares', fontsize=12)
    ax3.set_title('Annual Flare Counts by Class', fontsize=14, fontweight='bold')
    ax3.legend(title='Class')
    # Reduce x-tick density
    ax3.set_xticks(ax3.get_xticks()[::5])
    ax3.tick_params(axis='x', rotation=45)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig3_flare_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig3_flare_distribution.png")


def plot_sunspot_flare_correlation():
    """Analyze correlation between sunspot numbers and flare activity"""
    merged = merge_sunspot_flare_data()
    # Filter to period with flare data
    merged = merged[(merged['date'] >= '1975-01-01') & (merged['date'] <= '2017-12-01')].copy()
    merged = merged.dropna(subset=['ssn', 'total_flares'])

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Scatter plot: SSN vs Total Flares
    ax1 = axes[0, 0]
    ax1.scatter(merged['ssn'], merged['total_flares'], alpha=0.5, s=20, c='steelblue')

    # Add trend line
    slope, intercept, r_value, p_value, std_err = stats.linregress(merged['ssn'], merged['total_flares'])
    x_line = np.array([merged['ssn'].min(), merged['ssn'].max()])
    ax1.plot(x_line, intercept + slope * x_line, 'r-', linewidth=2,
             label=f'R² = {r_value**2:.3f}')

    ax1.set_xlabel('Monthly Sunspot Number', fontsize=12)
    ax1.set_ylabel('Monthly Flare Count', fontsize=12)
    ax1.set_title('Sunspot Number vs. Total Flares', fontsize=14, fontweight='bold')
    ax1.legend()

    # Time series overlay
    ax2 = axes[0, 1]
    ax2_twin = ax2.twinx()
    l1, = ax2.plot(merged['date'], merged['ssn'], color='orange', linewidth=1.5, label='Sunspot Number')
    l2, = ax2_twin.plot(merged['date'], merged['total_flares'], color='blue', linewidth=1.5, label='Flare Count')
    ax2.set_xlabel('Year', fontsize=12)
    ax2.set_ylabel('Sunspot Number', fontsize=12, color='orange')
    ax2_twin.set_ylabel('Monthly Flare Count', fontsize=12, color='blue')
    ax2.set_title('Sunspot Numbers and Flares Over Time', fontsize=14, fontweight='bold')
    ax2.legend(handles=[l1, l2], loc='upper right')

    # SSN vs M+X flares (severe flares)
    ax3 = axes[1, 0]
    merged['severe_flares'] = merged['m_flares'] + merged['x_flares']
    ax3.scatter(merged['ssn'], merged['severe_flares'], alpha=0.5, s=20, c='crimson')
    slope, intercept, r_value, p_value, std_err = stats.linregress(
        merged['ssn'], merged['severe_flares'])
    x_line = np.array([merged['ssn'].min(), merged['ssn'].max()])
    ax3.plot(x_line, intercept + slope * x_line, 'darkred', linewidth=2,
             label=f'R² = {r_value**2:.3f}')
    ax3.set_xlabel('Monthly Sunspot Number', fontsize=12)
    ax3.set_ylabel('M+X Class Flares (Monthly)', fontsize=12)
    ax3.set_title('Sunspot Number vs. Severe Flares (M & X class)', fontsize=14, fontweight='bold')
    ax3.legend()

    # Correlation heatmap
    ax4 = axes[1, 1]
    corr_cols = ['ssn', 'total_flares', 'c_flares', 'm_flares', 'x_flares']
    corr_matrix = merged[corr_cols].corr()
    im = ax4.imshow(corr_matrix.values, cmap='RdYlBu_r', vmin=-1, vmax=1)
    ax4.set_xticks(range(len(corr_cols)))
    ax4.set_yticks(range(len(corr_cols)))
    labels = ['SSN', 'Total', 'C-class', 'M-class', 'X-class']
    ax4.set_xticklabels(labels, rotation=45, ha='right')
    ax4.set_yticklabels(labels)
    ax4.set_title('Correlation Matrix', fontsize=14, fontweight='bold')

    # Add correlation values
    for i in range(len(corr_cols)):
        for j in range(len(corr_cols)):
            text = ax4.text(j, i, f'{corr_matrix.values[i, j]:.2f}',
                           ha='center', va='center', fontsize=10,
                           color='white' if abs(corr_matrix.values[i, j]) > 0.5 else 'black')

    plt.colorbar(im, ax=ax4, shrink=0.8)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig4_correlation_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig4_correlation_analysis.png")


def plot_model_results():
    """Plot ML model prediction results"""
    from models import SolarFlarePredictor, prepare_prediction_data

    merged = merge_sunspot_flare_data()
    X, y, features, df_prep = prepare_prediction_data(merged, horizon=1, target='ssn')

    # Train-test split
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    # Get dates for test set
    test_dates = df_prep.iloc[split_idx:split_idx + len(y_test)]['date'].values

    # Train and predict
    predictor = SolarFlarePredictor()
    predictor.fit(X_train, y_train, features)
    predictions = predictor.predict_individual(X_test)
    ensemble_pred = predictor.predict(X_test)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Actual vs Predicted (ensemble)
    ax1 = axes[0, 0]
    ax1.plot(test_dates, y_test, 'b-', linewidth=1, label='Actual', alpha=0.8)
    ax1.plot(test_dates, ensemble_pred, 'r-', linewidth=1, label='Predicted (Ensemble)', alpha=0.8)
    ax1.set_xlabel('Date', fontsize=12)
    ax1.set_ylabel('Sunspot Number', fontsize=12)
    ax1.set_title('Ensemble Model: Actual vs Predicted', fontsize=14, fontweight='bold')
    ax1.legend()
    ax1.xaxis.set_major_locator(mdates.YearLocator(5))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

    # Scatter: Actual vs Predicted
    ax2 = axes[0, 1]
    ax2.scatter(y_test, ensemble_pred, alpha=0.5, s=20, c='steelblue')
    ax2.plot([0, max(y_test)], [0, max(y_test)], 'r--', linewidth=2, label='Perfect prediction')
    r2 = np.corrcoef(y_test, ensemble_pred)[0, 1] ** 2
    ax2.set_xlabel('Actual Sunspot Number', fontsize=12)
    ax2.set_ylabel('Predicted Sunspot Number', fontsize=12)
    ax2.set_title(f'Prediction Accuracy (R² = {r2:.3f})', fontsize=14, fontweight='bold')
    ax2.legend()

    # Residuals
    ax3 = axes[1, 0]
    residuals = y_test - ensemble_pred
    ax3.scatter(ensemble_pred, residuals, alpha=0.5, s=20, c='green')
    ax3.axhline(y=0, color='r', linestyle='--', linewidth=2)
    ax3.set_xlabel('Predicted Sunspot Number', fontsize=12)
    ax3.set_ylabel('Residual (Actual - Predicted)', fontsize=12)
    ax3.set_title('Residual Analysis', fontsize=14, fontweight='bold')

    # Feature importance
    ax4 = axes[1, 1]
    importance = predictor.get_feature_importance()
    sorted_imp = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]
    features_top = [f[0].replace('ssn_', '').replace('_', ' ') for f in sorted_imp]
    values_top = [f[1] for f in sorted_imp]

    bars = ax4.barh(range(len(features_top)), values_top, color='teal')
    ax4.set_yticks(range(len(features_top)))
    ax4.set_yticklabels(features_top)
    ax4.invert_yaxis()
    ax4.set_xlabel('Importance Score', fontsize=12)
    ax4.set_title('Top 10 Feature Importance (Random Forest)', fontsize=14, fontweight='bold')

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig5_model_results.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig5_model_results.png")


def plot_prediction_horizons():
    """Compare prediction accuracy across different time horizons"""
    from models import SolarFlarePredictor, prepare_prediction_data

    merged = merge_sunspot_flare_data()
    horizons = [1, 3, 6, 12, 24]
    results = []

    for h in horizons:
        X, y, features, df_prep = prepare_prediction_data(merged, horizon=h, target='ssn')
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        predictor = SolarFlarePredictor()
        predictor.fit(X_train, y_train, features)
        metrics = predictor.evaluate(X_test, y_test)

        results.append({
            'horizon': h,
            'rmse': metrics['ensemble']['rmse'],
            'r2': metrics['ensemble']['r2'],
            'mae': metrics['ensemble']['mae']
        })
        print(f"  Horizon {h} months: R² = {metrics['ensemble']['r2']:.3f}")

    results_df = pd.DataFrame(results)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # R² vs horizon
    ax1 = axes[0]
    ax1.plot(results_df['horizon'], results_df['r2'], 'bo-', linewidth=2, markersize=10)
    ax1.set_xlabel('Prediction Horizon (months)', fontsize=12)
    ax1.set_ylabel('R² Score', fontsize=12)
    ax1.set_title('Prediction Accuracy vs. Forecast Horizon', fontsize=14, fontweight='bold')
    ax1.set_ylim(0, 1)
    ax1.grid(True, alpha=0.3)

    # RMSE vs horizon
    ax2 = axes[1]
    ax2.plot(results_df['horizon'], results_df['rmse'], 'ro-', linewidth=2, markersize=10)
    ax2.set_xlabel('Prediction Horizon (months)', fontsize=12)
    ax2.set_ylabel('RMSE', fontsize=12)
    ax2.set_title('Prediction Error vs. Forecast Horizon', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / 'fig6_prediction_horizons.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved: fig6_prediction_horizons.png")


def generate_all_figures():
    """Generate all figures for the paper"""
    print("\n" + "="*60)
    print("GENERATING FIGURES FOR RESEARCH PAPER")
    print("="*60)

    print("\n1. Plotting 275-year sunspot history...")
    plot_sunspot_history()

    print("\n2. Analyzing solar cycles...")
    plot_solar_cycles()

    print("\n3. Analyzing flare distribution...")
    plot_flare_distribution()

    print("\n4. Analyzing sunspot-flare correlation...")
    plot_sunspot_flare_correlation()

    print("\n5. Plotting model results...")
    plot_model_results()

    print("\n6. Analyzing prediction horizons...")
    plot_prediction_horizons()

    print("\n" + "="*60)
    print(f"All figures saved to: {FIGURES_DIR}")
    print("="*60)


if __name__ == "__main__":
    generate_all_figures()
