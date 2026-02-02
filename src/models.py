"""
Machine Learning Models for Solar Activity Prediction
Author: Edward Xiong
Diamond Bar High School

This module implements multiple ML approaches for predicting solar flare activity
based on sunspot number time series data.
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, Lasso
from sklearn.svm import SVR
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')


def create_lag_features(df, target_col='ssn', lags=[1, 2, 3, 6, 12, 24, 36]):
    """Create lagged features for time series prediction"""
    df = df.copy()
    for lag in lags:
        df[f'{target_col}_lag_{lag}'] = df[target_col].shift(lag)
    return df


def create_rolling_features(df, target_col='ssn', windows=[3, 6, 12, 24]):
    """Create rolling statistics features"""
    df = df.copy()
    for window in windows:
        df[f'{target_col}_rolling_mean_{window}'] = df[target_col].rolling(window=window).mean()
        df[f'{target_col}_rolling_std_{window}'] = df[target_col].rolling(window=window).std()
        df[f'{target_col}_rolling_min_{window}'] = df[target_col].rolling(window=window).min()
        df[f'{target_col}_rolling_max_{window}'] = df[target_col].rolling(window=window).max()
    return df


def create_solar_cycle_features(df):
    """Create features based on the ~11 year solar cycle"""
    df = df.copy()
    # Approximate 11-year (132 month) cycle
    cycle_period = 132
    df['cycle_phase'] = (df.index % cycle_period) / cycle_period
    df['cycle_sin'] = np.sin(2 * np.pi * df['cycle_phase'])
    df['cycle_cos'] = np.cos(2 * np.pi * df['cycle_phase'])

    # Derivative (rate of change)
    df['ssn_diff_1'] = df['ssn'].diff(1)
    df['ssn_diff_3'] = df['ssn'].diff(3)
    df['ssn_diff_12'] = df['ssn'].diff(12)

    return df


def prepare_prediction_data(df, horizon=1, target='ssn'):
    """
    Prepare data for prediction with specified forecast horizon

    Args:
        df: DataFrame with 'ssn' column
        horizon: months ahead to predict (1, 3, 6, 12, etc.)
        target: column to predict ('ssn' or 'total_flares')

    Returns:
        X, y, feature_names
    """
    # Create target (shifted future value)
    df = df.copy()
    df['target'] = df[target].shift(-horizon)

    # Create features
    df = create_lag_features(df)
    df = create_rolling_features(df)
    df = create_solar_cycle_features(df)

    # Define feature columns
    feature_cols = [c for c in df.columns if c not in ['date', 'year', 'month', 'day',
                   'decimal_year', 'ssn_error', 'n_obs', 'provisional', 'year_month',
                   'target', 'total_flares', 'c_flares', 'm_flares', 'x_flares',
                   'max_intensity', 'mean_intensity']]

    # Drop rows with NaN
    df = df.dropna(subset=feature_cols + ['target'])

    X = df[feature_cols].values
    y = df['target'].values

    return X, y, feature_cols, df


class SolarFlarePredictor:
    """Ensemble model for solar activity prediction"""

    def __init__(self):
        self.models = {
            'random_forest': RandomForestRegressor(
                n_estimators=100, max_depth=10, random_state=42, n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingRegressor(
                n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42
            ),
            'ridge': Ridge(alpha=1.0),
            'svr': SVR(kernel='rbf', C=100, gamma='scale'),
        }
        self.scaler = StandardScaler()
        self.fitted_models = {}
        self.feature_names = None

    def fit(self, X, y, feature_names=None):
        """Fit all models"""
        self.feature_names = feature_names
        X_scaled = self.scaler.fit_transform(X)

        for name, model in self.models.items():
            print(f"  Fitting {name}...")
            model.fit(X_scaled, y)
            self.fitted_models[name] = model

    def predict(self, X):
        """Predict using ensemble (average of all models)"""
        X_scaled = self.scaler.transform(X)
        predictions = []
        for name, model in self.fitted_models.items():
            pred = model.predict(X_scaled)
            predictions.append(pred)
        return np.mean(predictions, axis=0)

    def predict_individual(self, X):
        """Get predictions from each model"""
        X_scaled = self.scaler.transform(X)
        results = {}
        for name, model in self.fitted_models.items():
            results[name] = model.predict(X_scaled)
        return results

    def evaluate(self, X, y):
        """Evaluate all models and ensemble"""
        X_scaled = self.scaler.transform(X)
        results = {}

        for name, model in self.fitted_models.items():
            pred = model.predict(X_scaled)
            results[name] = {
                'rmse': np.sqrt(mean_squared_error(y, pred)),
                'mae': mean_absolute_error(y, pred),
                'r2': r2_score(y, pred)
            }

        # Ensemble
        ensemble_pred = self.predict(X)
        results['ensemble'] = {
            'rmse': np.sqrt(mean_squared_error(y, ensemble_pred)),
            'mae': mean_absolute_error(y, ensemble_pred),
            'r2': r2_score(y, ensemble_pred)
        }

        return results

    def get_feature_importance(self):
        """Get feature importance from Random Forest"""
        if 'random_forest' in self.fitted_models:
            rf = self.fitted_models['random_forest']
            importance = rf.feature_importances_
            if self.feature_names is not None:
                return dict(zip(self.feature_names, importance))
            return importance
        return None


def cross_validate_models(X, y, n_splits=5):
    """Perform time series cross-validation"""
    tscv = TimeSeriesSplit(n_splits=n_splits)
    scaler = StandardScaler()

    models = {
        'Random Forest': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42),
        'Ridge Regression': Ridge(alpha=1.0),
        'SVR': SVR(kernel='rbf', C=100),
    }

    results = {}
    for name, model in models.items():
        rmse_scores = []
        r2_scores = []

        for train_idx, test_idx in tscv.split(X):
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]

            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)

            model.fit(X_train_scaled, y_train)
            pred = model.predict(X_test_scaled)

            rmse_scores.append(np.sqrt(mean_squared_error(y_test, pred)))
            r2_scores.append(r2_score(y_test, pred))

        results[name] = {
            'rmse_mean': np.mean(rmse_scores),
            'rmse_std': np.std(rmse_scores),
            'r2_mean': np.mean(r2_scores),
            'r2_std': np.std(r2_scores),
        }

    return results


if __name__ == "__main__":
    from data_loader import merge_sunspot_flare_data

    print("Loading data...")
    df = merge_sunspot_flare_data()

    print("\nPreparing features for 1-month ahead prediction...")
    X, y, features, df_prep = prepare_prediction_data(df, horizon=1, target='ssn')
    print(f"  Features: {len(features)}")
    print(f"  Samples: {len(X)}")

    # Split data (80% train, 20% test, preserving time order)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    print(f"  Training samples: {len(X_train)}")
    print(f"  Test samples: {len(X_test)}")

    print("\nTraining models...")
    predictor = SolarFlarePredictor()
    predictor.fit(X_train, y_train, features)

    print("\nEvaluating on test set...")
    results = predictor.evaluate(X_test, y_test)

    print("\n" + "="*60)
    print("MODEL PERFORMANCE (1-month ahead SSN prediction)")
    print("="*60)
    for model, metrics in results.items():
        print(f"\n{model}:")
        print(f"  RMSE: {metrics['rmse']:.2f}")
        print(f"  MAE:  {metrics['mae']:.2f}")
        print(f"  R²:   {metrics['r2']:.3f}")

    print("\nTop 10 Important Features:")
    importance = predictor.get_feature_importance()
    sorted_imp = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]
    for feat, imp in sorted_imp:
        print(f"  {feat}: {imp:.4f}")

    print("\n\nCross-validation results:")
    cv_results = cross_validate_models(X, y, n_splits=5)
    for model, metrics in cv_results.items():
        print(f"\n{model}:")
        print(f"  RMSE: {metrics['rmse_mean']:.2f} (+/- {metrics['rmse_std']:.2f})")
        print(f"  R²:   {metrics['r2_mean']:.3f} (+/- {metrics['r2_std']:.3f})")
