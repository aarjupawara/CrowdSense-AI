"""
CrowdSense - Engine 1: Exploratory Data Analysis for Dublin Pedestrian Footfall
Generates non-blocking analytical charts and JSON statistical summaries.
"""

import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FootfallEDA")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "footfall" / "dublin_footfall_hourly.parquet"
REPORTS_DIR = PROJECT_ROOT / "reports" / "footfall"


def run_footfall_eda() -> dict:
    """Executes exploratory analysis, computes statistics, and renders figures."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"Loading footfall parquet from: {PROCESSED_PATH}")
    df = pd.read_parquet(PROCESSED_PATH)

    # Filter to non-null pedestrian counts
    df_valid = df.dropna(subset=["pedestrian_count"]).copy()
    df_valid["hour"] = df_valid["timestamp"].dt.hour
    df_valid["day_of_week"] = df_valid["timestamp"].dt.day_name()
    df_valid["month_year"] = df_valid["timestamp"].dt.to_period("M").astype(str)
    df_valid["is_weekend"] = df_valid["timestamp"].dt.dayofweek.isin([5, 6])

    # 1. Statistical Summary
    stats = {
        "total_records": len(df),
        "valid_records": len(df_valid),
        "missing_records": int(df["pedestrian_count"].isna().sum()),
        "missing_percentage": round(float(df["pedestrian_count"].isna().mean() * 100), 2),
        "start_date": str(df["timestamp"].min()),
        "end_date": str(df["timestamp"].max()),
        "unique_locations": int(df["location_name"].nunique()),
        "mean_footfall": round(float(df_valid["pedestrian_count"].mean()), 2),
        "median_footfall": round(float(df_valid["pedestrian_count"].median()), 2),
        "std_footfall": round(float(df_valid["pedestrian_count"].std()), 2),
        "max_footfall": float(df_valid["pedestrian_count"].max()),
        "min_footfall": float(df_valid["pedestrian_count"].min()),
    }
    logger.info(f"EDA Summary: {stats}")

    # Set visualization theme
    sns.set_theme(style="whitegrid")

    # 2. Plot 1: Hourly Profile (Weekday vs Weekend)
    plt.figure(figsize=(10, 5))
    hourly_summary = df_valid.groupby(["hour", "is_weekend"])["pedestrian_count"].mean().reset_index()
    hourly_summary["Day Type"] = hourly_summary["is_weekend"].map({False: "Weekday (Mon-Fri)", True: "Weekend (Sat-Sun)"})
    sns.lineplot(data=hourly_summary, x="hour", y="pedestrian_count", hue="Day Type", marker="o", linewidth=2.5)
    plt.title("Dublin Pedestrian Footfall: Average Hourly Profile (2023-2024)", fontsize=13, fontweight="bold")
    plt.xlabel("Hour of Day (0-23 UTC)")
    plt.ylabel("Average Pedestrian Count / Hour")
    plt.xticks(range(24))
    plt.tight_layout()
    plot1_path = REPORTS_DIR / "hourly_footfall_profile.png"
    plt.savefig(plot1_path, dpi=200)
    plt.close()
    logger.info(f"Saved: {plot1_path.name}")

    # 3. Plot 2: Heatmap of Day of Week vs Hour
    plt.figure(figsize=(11, 6))
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    pivot_heatmap = df_valid.pivot_table(index="day_of_week", columns="hour", values="pedestrian_count", aggfunc="mean").reindex(days_order)
    sns.heatmap(pivot_heatmap, cmap="YlOrRd", annot=False, fmt=".0f", cbar_kws={"label": "Mean Pedestrians / Hr"})
    plt.title("Footfall Intensity Heatmap: Day of Week vs. Hour of Day", fontsize=13, fontweight="bold")
    plt.xlabel("Hour of Day (0-23 UTC)")
    plt.ylabel("Day of Week")
    plt.tight_layout()
    plot2_path = REPORTS_DIR / "heat_calendar.png"
    plt.savefig(plot2_path, dpi=200)
    plt.close()
    logger.info(f"Saved: {plot2_path.name}")

    # 4. Plot 3: Top 10 Locations by Total Volume
    plt.figure(figsize=(10, 6))
    top_locs = df_valid.groupby("location_name")["pedestrian_count"].mean().sort_values(ascending=False).head(10).reset_index()
    sns.barplot(data=top_locs, y="location_name", x="pedestrian_count", palette="Blues_r")
    plt.title("Top 10 High-Footfall Central Dublin Corridors", fontsize=13, fontweight="bold")
    plt.xlabel("Mean Pedestrian Count per Hour")
    plt.ylabel("Location")
    plt.tight_layout()
    plot3_path = REPORTS_DIR / "top_locations_volume.png"
    plt.savefig(plot3_path, dpi=200)
    plt.close()
    logger.info(f"Saved: {plot3_path.name}")

    # 5. Plot 4: Monthly Trend across 2023-2024
    plt.figure(figsize=(12, 5))
    monthly_trend = df_valid.groupby("month_year")["pedestrian_count"].mean().reset_index()
    sns.barplot(data=monthly_trend, x="month_year", y="pedestrian_count", color="#1f77b4")
    plt.xticks(rotation=45)
    plt.title("Dublin Pedestrian Footfall Monthly Trend (2023 - 2024)", fontsize=13, fontweight="bold")
    plt.xlabel("Month")
    plt.ylabel("Mean Pedestrian Count / Hour")
    plt.tight_layout()
    plot4_path = REPORTS_DIR / "monthly_seasonality.png"
    plt.savefig(plot4_path, dpi=200)
    plt.close()
    logger.info(f"Saved: {plot4_path.name}")

    # Save JSON summary
    summary_path = REPORTS_DIR / "eda_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    logger.info(f"Saved summary metrics to: {summary_path.name}")

    return stats


if __name__ == "__main__":
    run_footfall_eda()
