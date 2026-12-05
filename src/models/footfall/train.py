"""
CrowdSense - Engine 1: Multi-Horizon Footfall Forecasting & Benchmarking Pipeline
Trains and evaluates Baselines, HistGradientBoosting, and XGBoost across 1h, 3h, 6h, 12h, and 24h horizons.
Computes MAE, RMSE, R2, WAPE, and sMAPE strictly chronologically on 2023-2025 Dublin footfall data.
Computes empirical residual quantiles for rigorous confidence intervals.
"""

import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import HistGradientBoostingRegressor

try:
    from xgboost import XGBRegressor
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

from src.evaluation.regression_metrics import (
    calculate_per_location_metrics,
    calculate_regression_metrics,
)
from src.features.footfall_features import (
    FEATURE_COLUMNS,
    create_chronological_splits,
    engineer_time_series_features,
)
from src.models.footfall.baselines import evaluate_baselines

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FootfallTrain")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "footfall" / "dublin_footfall_hourly.parquet"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts" / "footfall"
REPORTS_DIR = PROJECT_ROOT / "reports" / "footfall"

HORIZONS = ["target_h1", "target_h3", "target_h6", "target_h12", "target_h24"]


def train_multi_horizon_benchmark():
    """Executes multi-horizon training and benchmark evaluation."""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    logger.info(f"Loading footfall dataset: {PROCESSED_PATH.name}")
    df_raw = pd.read_parquet(PROCESSED_PATH)

    logger.info("Computing zero-leakage time-series lag and cyclical features...")
    df_feat = engineer_time_series_features(df_raw, include_targets=True)

    multi_horizon_results = {}
    residual_quantiles = {}

    for horizon in HORIZONS:
        logger.info(f"\n==================== EVALUATING HORIZON: {horizon} ====================")
        train_df, val_df, test_df = create_chronological_splits(df_feat, target_col=horizon)

        X_train = train_df[FEATURE_COLUMNS]
        y_train = train_df[horizon]
        X_val = val_df[FEATURE_COLUMNS]
        y_val = val_df[horizon]
        X_test = test_df[FEATURE_COLUMNS]
        y_test = test_df[horizon]

        # 1. Baselines
        val_baselines = evaluate_baselines(val_df, target_col=horizon)
        test_baselines = evaluate_baselines(test_df, target_col=horizon)

        # 2. Candidate ML Models
        # Candidate A: HistGradientBoosting
        hgb = HistGradientBoostingRegressor(max_iter=150, max_depth=8, learning_rate=0.08, random_state=42)
        hgb.fit(X_train, y_train)
        hgb_val_pred = hgb.predict(X_val)
        hgb_val_metrics = calculate_regression_metrics(y_val.values, hgb_val_pred)

        # Candidate B: XGBoost
        if HAS_XGBOOST:
            xgb = XGBRegressor(n_estimators=150, max_depth=6, learning_rate=0.08, subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1)
            xgb.fit(X_train, y_train)
            xgb_val_pred = xgb.predict(X_val)
            xgb_val_metrics = calculate_regression_metrics(y_val.values, xgb_val_pred)
        else:
            xgb = hgb
            xgb_val_metrics = hgb_val_metrics
            xgb_val_pred = hgb_val_pred

        # Select Horizon Champion by Validation MAE
        if xgb_val_metrics["mae"] <= hgb_val_metrics["mae"]:
            champ_name = "XGBoost"
            champ_model = xgb
            champ_val_pred = xgb_val_pred
            champ_val_metrics = xgb_val_metrics
        else:
            champ_name = "HistGradientBoosting"
            champ_model = hgb
            champ_val_pred = hgb_val_pred
            champ_val_metrics = hgb_val_metrics

        # Final Evaluation on Held-Out Test Set (Jul - Dec 2025)
        test_pred = champ_model.predict(X_test)
        test_metrics = calculate_regression_metrics(y_test.values, test_pred)

        # Empirical Residual Quantiles for Defensible Uncertainty Bounds (10th and 90th percentiles)
        val_residuals = y_val.values - champ_val_pred
        q10 = float(np.percentile(val_residuals, 10))
        q90 = float(np.percentile(val_residuals, 90))
        residual_quantiles[horizon] = {"q10_underpredict": round(q10, 2), "q90_overpredict": round(q90, 2)}

        logger.info(f"Horizon {horizon} Test [{champ_name}]: MAE={test_metrics['mae']}, RMSE={test_metrics['rmse']}, R2={test_metrics['r2']}, WAPE={test_metrics['wape']}%")

        multi_horizon_results[horizon] = {
            "champion_model": champ_name,
            "validation_metrics": champ_val_metrics,
            "test_metrics": test_metrics,
            "baselines_val": val_baselines,
            "baselines_test": test_baselines,
            "residual_quantiles": residual_quantiles[horizon],
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }

        # Save Primary 1-Hour Horizon Artifact
        if horizon == "target_h1":
            joblib.dump(champ_model, ARTIFACTS_DIR / "footfall_model.joblib")
            logger.info("Saved primary 1-hour champion model artifact.")

            # Per-Location Analysis for Primary Horizon
            test_eval_df = test_df[["timestamp", "location_name", horizon]].copy()
            test_eval_df["predicted"] = test_pred
            test_eval_df = test_eval_df.rename(columns={horizon: "actual"})
            loc_metrics_df = calculate_per_location_metrics(test_eval_df)
            multi_horizon_results["per_location_test_h1"] = loc_metrics_df.to_dict(orient="records")

            # Render Plots
            sns.set_theme(style="whitegrid")
            plt.figure(figsize=(12, 5))
            sample_vis = test_eval_df.head(200)
            plt.plot(sample_vis["timestamp"], sample_vis["actual"], label="Actual Footfall", color="#1f77b4", linewidth=2)
            plt.plot(sample_vis["timestamp"], sample_vis["predicted"], label=f"Predicted ({champ_name})", color="#ff7f0e", linestyle="--", linewidth=2)
            plt.title("Dublin Pedestrian Forecast vs Actual (Held-Out Test Period: Jul-Dec 2025)", fontsize=13, fontweight="bold")
            plt.xlabel("Timestamp (UTC)")
            plt.ylabel("Pedestrian Count / Hour")
            plt.legend()
            plt.tight_layout()
            plt.savefig(REPORTS_DIR / "forecast_actual_vs_pred.png", dpi=200)
            plt.close()

    # Save feature columns
    with open(ARTIFACTS_DIR / "footfall_features.json", "w", encoding="utf-8") as f:
        json.dump(FEATURE_COLUMNS, f, indent=2)

    # Save comprehensive evaluation report
    with open(ARTIFACTS_DIR / "footfall_evaluation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(multi_horizon_results, f, indent=2)

    with open(REPORTS_DIR / "multi_horizon_metrics.json", "w", encoding="utf-8") as f:
        json.dump(multi_horizon_results, f, indent=2)

    logger.info("Multi-horizon benchmark training & evaluation completed successfully.")
    return multi_horizon_results


if __name__ == "__main__":
    train_multi_horizon_benchmark()
