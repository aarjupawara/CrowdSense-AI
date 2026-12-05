"""
CrowdSense - Engine 2: Crowd Counting and Density Estimation Metrics
Calculates MAE, RMSE, and per-density-band performance on crowd images.
"""


import numpy as np


def calculate_crowd_metrics(
    actual_counts: list[float],
    pred_counts: list[float]
) -> dict[str, float]:
    """
    Computes industry-standard crowd counting benchmark metrics (MAE, RMSE, MAPE).
    """
    y_true = np.asarray(actual_counts, dtype=np.float64)
    y_pred = np.asarray(pred_counts, dtype=np.float64)

    if len(y_true) == 0:
        return {"mae": 0.0, "rmse": 0.0, "mape": 0.0, "sample_count": 0}

    errors = np.abs(y_true - y_pred)
    mae = float(np.mean(errors))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    
    eps = 1.0
    mape = float(np.mean(errors / (y_true + eps)) * 100)

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "mape": round(mape, 2),
        "sample_count": len(y_true),
        "max_error": round(float(np.max(errors)), 2),
        "min_error": round(float(np.min(errors)), 2),
    }
