"""
CrowdSense - Engine 1: Feature Engineering Pipeline for Pedestrian Footfall Forecasting
Strict Zero-Leakage Guarantee: All lag and rolling window features use strictly past observations.
"""

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger("FootfallFeatures")

# Defined numerical and categorical feature sets
CALENDAR_FEATURES = [
    "hour", "day_of_week", "month", "is_weekend",
    "hour_sin", "hour_cos", "day_sin", "day_cos", "month_sin", "month_cos"
]

LAG_FEATURES = ["lag_1h", "lag_2h", "lag_24h", "lag_168h"]
ROLLING_FEATURES = ["rolling_mean_6h", "rolling_mean_24h", "rolling_std_24h"]

FEATURE_COLUMNS = CALENDAR_FEATURES + LAG_FEATURES + ROLLING_FEATURES


def build_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    """Computes calendar and continuous cyclical trigonometric encodings."""
    df = df.copy()
    ts = pd.to_datetime(df["timestamp"])
    
    df["hour"] = ts.dt.hour
    df["day_of_week"] = ts.dt.day_of_week
    df["month"] = ts.dt.month
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    # Cyclical encodings
    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24.0)
    
    df["day_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7.0)
    df["day_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7.0)
    
    df["month_sin"] = np.sin(2 * np.pi * (df["month"] - 1) / 12.0)
    df["month_cos"] = np.cos(2 * np.pi * (df["month"] - 1) / 12.0)
    
    return df


def engineer_time_series_features(
    df: pd.DataFrame,
    include_targets: bool = True
) -> pd.DataFrame:
    """
    Constructs past lag features, rolling statistics, and future target horizons.
    Ensures zero future leakage by grouping per location and shifting backward in time.
    """
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(by=["location_name", "timestamp"]).reset_index(drop=True)

    # 1. Calendar features
    df = build_calendar_features(df)

    # 2. Lag and Rolling features per sensor location
    grouped = df.groupby("location_name")["pedestrian_count"]

    # Strictly past values
    df["lag_1h"] = grouped.shift(1)
    df["lag_2h"] = grouped.shift(2)
    df["lag_24h"] = grouped.shift(24)
    df["lag_168h"] = grouped.shift(168)  # Exactly 1 week prior (same day & hour)

    # Shift(1) guarantees current hour t is excluded from the rolling statistics
    shifted = grouped.shift(1)
    df["rolling_mean_6h"] = shifted.rolling(window=6, min_periods=3).mean()
    df["rolling_mean_24h"] = shifted.rolling(window=24, min_periods=12).mean()
    df["rolling_std_24h"] = shifted.rolling(window=24, min_periods=12).std()

    # 3. Targets for direct multi-horizon forecasting (only during training/evaluation)
    if include_targets:
        df["target_h1"] = grouped.shift(-1)   # t + 1 hour
        df["target_h3"] = grouped.shift(-3)   # t + 3 hours
        df["target_h6"] = grouped.shift(-6)   # t + 6 hours
        df["target_h12"] = grouped.shift(-12) # t + 12 hours
        df["target_h24"] = grouped.shift(-24) # t + 24 hours

    return df


def create_chronological_splits(
    df: pd.DataFrame,
    target_col: str = "target_h1"
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Splits the dataset strictly chronologically:
      - Train: Jan 1, 2023 - Dec 31, 2024 (24 months / 2 years)
      - Validation: Jan 1, 2025 - Jun 30, 2025 (6 months)
      - Held-Out Test: Jul 1, 2025 - Dec 31, 2025 (6 months)
    """
    # Clean NaNs in features and selected target
    cols_to_check = FEATURE_COLUMNS + [target_col]
    clean_df = df.dropna(subset=cols_to_check).copy()

    train_mask = (clean_df["timestamp"] >= "2023-01-01") & (clean_df["timestamp"] < "2025-01-01")
    val_mask = (clean_df["timestamp"] >= "2025-01-01") & (clean_df["timestamp"] < "2025-07-01")
    test_mask = (clean_df["timestamp"] >= "2025-07-01") & (clean_df["timestamp"] <= "2025-12-31 23:00:00")

    train_df = clean_df[train_mask].reset_index(drop=True)
    val_df = clean_df[val_mask].reset_index(drop=True)
    test_df = clean_df[test_mask].reset_index(drop=True)

    logger.info(
        f"Chronological Split for {target_col}: "
        f"Train={len(train_df):,} rows, Val={len(val_df):,} rows, Test={len(test_df):,} rows"
    )
    return train_df, val_df, test_df
