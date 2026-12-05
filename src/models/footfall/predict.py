"""
CrowdSense - Engine 1: Real-Time Footfall Inference & Multi-Horizon Forecasting Interface
Provides a clean, validated prediction service for backend API and personalized comfort engine.
"""

import json
import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.features.footfall_features import (
    FEATURE_COLUMNS,
    build_calendar_features,
)

logger = logging.getLogger("FootfallPredictor")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
MODEL_PATH = PROJECT_ROOT / "artifacts" / "footfall" / "footfall_model.joblib"
METRICS_PATH = PROJECT_ROOT / "artifacts" / "footfall" / "footfall_evaluation_metrics.json"


class FootfallPredictor:
    """
    Production-grade inference service for pedestrian footfall forecasting.
    Loads trained champion XGBoost model and provides multi-horizon forecasts with confidence bands.
    """

    def __init__(self, model_path: Path | None = None):
        self.model_path = model_path or MODEL_PATH
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model artifact not found at {self.model_path}. Please train model first.")
        
        logger.info(f"Loading footfall champion model from {self.model_path.name}...")
        self.model = joblib.load(self.model_path)
        
        # Load evaluation metrics for empirical residual-based confidence bounds
        self.metadata = {}
        if METRICS_PATH.exists():
            with open(METRICS_PATH, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
        
        # Empirical residual quantiles from validation set (asymmetric 80% coverage interval)
        h1_meta = self.metadata.get("target_h1", {})
        self.q10 = h1_meta.get("residual_quantiles", {}).get("q10_underpredict", -150.0)
        self.q90 = h1_meta.get("residual_quantiles", {}).get("q90_overpredict", 150.0)
        self.model_type = h1_meta.get("champion_model", "XGBoost")

    def predict_next_hours(
        self,
        location_name: str,
        current_timestamp: str | pd.Timestamp,
        recent_counts: list[float],
        horizon_hours: int = 1
    ) -> dict[str, Any]:
        """
        Generates a forward forecast for a given location.
        
        Args:
            location_name: Name of the corridor / destination (e.g. 'Grafton st/Monsoon').
            current_timestamp: Time of the current observation.
            recent_counts: Ordered historical hourly observations leading up to current_timestamp
                           (Must have at least recent counts, ideally 24-168 hours for full lag fidelity).
            horizon_hours: Horizon ahead to forecast (1 to 24).
            
        Returns:
            Dictionary matching CrowdSense API specification.
        """
        curr_ts = pd.to_datetime(current_timestamp)
        forecast_ts = curr_ts + pd.Timedelta(hours=horizon_hours)

        if len(recent_counts) == 0:
            raise ValueError("recent_counts cannot be empty. Historical observations required.")

        # Extract lags from recent history
        last_obs = float(recent_counts[-1])
        lag_1 = last_obs
        lag_2 = float(recent_counts[-2]) if len(recent_counts) >= 2 else lag_1
        lag_24 = float(recent_counts[-24]) if len(recent_counts) >= 24 else lag_1
        lag_168 = float(recent_counts[-168]) if len(recent_counts) >= 168 else lag_24

        rolling_6 = float(np.mean(recent_counts[-6:])) if len(recent_counts) >= 3 else lag_1
        rolling_24 = float(np.mean(recent_counts[-24:])) if len(recent_counts) >= 12 else lag_1
        rolling_std_24 = float(np.std(recent_counts[-24:])) if len(recent_counts) >= 12 else (rolling_24 * 0.25)

        # Build feature vector for the forecast timestamp
        row = {
            "timestamp": forecast_ts,
            "location_name": location_name,
            "lag_1h": lag_1,
            "lag_2h": lag_2,
            "lag_24h": lag_24,
            "lag_168h": lag_168,
            "rolling_mean_6h": rolling_6,
            "rolling_mean_24h": rolling_24,
            "rolling_std_24h": rolling_std_24,
        }

        df_single = pd.DataFrame([row])
        df_single = build_calendar_features(df_single)
        X = df_single[FEATURE_COLUMNS]

        # Predict
        raw_pred = float(self.model.predict(X)[0])
        forecast_count = max(0.0, round(raw_pred, 1))

        # Empirical residual quantile interval (80% coverage based on validation set)
        ci_lower = max(0.0, round(forecast_count + self.q10, 1))
        ci_upper = max(0.0, round(forecast_count + self.q90, 1))

        return {
            "location_name": location_name,
            "base_timestamp": curr_ts.isoformat(),
            "forecast_timestamp": forecast_ts.isoformat(),
            "horizon_hours": horizon_hours,
            "forecasted_pedestrians": forecast_count,
            "confidence_interval_low": ci_lower,
            "confidence_interval_high": ci_upper,
            "uncertainty_method": "empirical_residual_quantiles_q10_q90",
            "model_type": self.model_type,
            "model_version": "1.1.0-dublin-xgb-2025",
            "unit": "pedestrians_per_hour",
            "disclaimer": "Forecast indicates pedestrian street flow through counter, not physical indoor venue occupancy."
        }
