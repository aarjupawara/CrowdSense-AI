"""
CrowdSense - Engine 1: Baseline Forecasting Models for Pedestrian Footfall
Provides reference baselines (Persistence, Daily Seasonal Naive, Weekly Seasonal Naive).
"""


import numpy as np
import pandas as pd

from src.evaluation.regression_metrics import calculate_regression_metrics


class FootfallBaselines:
    """Implements non-parametric seasonal and persistence baselines for benchmarking."""

    @staticmethod
    def predict_persistence(df: pd.DataFrame) -> np.ndarray:
        """
        Persistence Baseline: Assumes future footfall equals current observed footfall (lag_1h / current).
        """
        return df["pedestrian_count"].values

    @staticmethod
    def predict_daily_seasonal_naive(df: pd.DataFrame) -> np.ndarray:
        """
        Daily Seasonal Naive: Predicts the same footfall recorded at this exact hour yesterday (lag_24h).
        """
        return df["lag_24h"].values

    @staticmethod
    def predict_weekly_seasonal_naive(df: pd.DataFrame) -> np.ndarray:
        """
        Weekly Seasonal Naive: Predicts the exact footfall recorded at this hour on the same weekday last week (lag_168h).
        Recognized industry standard baseline for human mobility rhythms.
        """
        return df["lag_168h"].values


def evaluate_baselines(
    test_df: pd.DataFrame,
    target_col: str = "target_h1"
) -> dict[str, dict[str, float]]:
    """Evaluates all standard baselines on a given evaluation set."""
    y_true = test_df[target_col].values
    results = {}

    # Persistence
    pred_persist = FootfallBaselines.predict_persistence(test_df)
    results["persistence"] = calculate_regression_metrics(y_true, pred_persist, prefix="persist_")

    # Daily Naive
    pred_daily = FootfallBaselines.predict_daily_seasonal_naive(test_df)
    results["daily_seasonal_naive"] = calculate_regression_metrics(y_true, pred_daily, prefix="daily_")

    # Weekly Naive
    pred_weekly = FootfallBaselines.predict_weekly_seasonal_naive(test_df)
    results["weekly_seasonal_naive"] = calculate_regression_metrics(y_true, pred_weekly, prefix="weekly_")

    return results
