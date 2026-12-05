"""
CrowdSense - Regression Evaluation Metrics for Footfall Forecasting
"""


import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def calculate_regression_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    prefix: str = ""
) -> dict[str, float]:
    """
    Computes standard regression metrics (MAE, RMSE, R2, MAPE).
    """
    y_t = np.asarray(y_true, dtype=np.float64)
    y_p = np.asarray(y_pred, dtype=np.float64)
    
    # Filter out NaNs if any
    mask = ~(np.isnan(y_t) | np.isnan(y_p))
    y_t = y_t[mask]
    y_p = y_p[mask]

    if len(y_t) == 0:
        return {
            f"{prefix}mae": float("nan"),
            f"{prefix}rmse": float("nan"),
            f"{prefix}r2": float("nan"),
            f"{prefix}mape": float("nan"),
            f"{prefix}sample_count": 0
        }

    mae = float(mean_absolute_error(y_t, y_p))
    # RMSE calculation compatible across scikit-learn versions
    mse = float(mean_squared_error(y_t, y_p))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_t, y_p))
    
    # Epsilon-smoothed MAPE to avoid division by zero
    eps = 1.0
    mape = float(np.mean(np.abs((y_t - y_p) / (y_t + eps))) * 100)

    # WAPE (Weighted Absolute Percentage Error = sum(|y - y_hat|) / sum(y) * 100)
    # Industry standard for footfall: robust against night-time zeros
    sum_actual = float(np.sum(y_t))
    wape = float((np.sum(np.abs(y_t - y_p)) / (sum_actual + eps)) * 100) if sum_actual >= 0 else 0.0

    # sMAPE (Symmetric Mean Absolute Percentage Error)
    smape_denom = (np.abs(y_t) + np.abs(y_p) + eps) / 2.0
    smape = float(np.mean(np.abs(y_t - y_p) / smape_denom) * 100)

    return {
        f"{prefix}mae": round(mae, 2),
        f"{prefix}rmse": round(rmse, 2),
        f"{prefix}r2": round(r2, 4),
        f"{prefix}wape": round(wape, 2),
        f"{prefix}smape": round(smape, 2),
        f"{prefix}mape": round(mape, 2),
        f"{prefix}sample_count": len(y_t)
    }


def calculate_per_location_metrics(
    df: pd.DataFrame,
    actual_col: str = "actual",
    pred_col: str = "predicted",
    location_col: str = "location_name"
) -> pd.DataFrame:
    """
    Computes per-location error statistics to detect location-specific biases.
    """
    records = []
    for loc, group in df.groupby(location_col):
        m = calculate_regression_metrics(group[actual_col].values, group[pred_col].values)
        records.append({
            "location_name": loc,
            "sample_count": m["sample_count"],
            "mae": m["mae"],
            "rmse": m["rmse"],
            "r2": m["r2"],
            "mape": m["mape"]
        })
    return pd.DataFrame(records).sort_values(by="mae")
