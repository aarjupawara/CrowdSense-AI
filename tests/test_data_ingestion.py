"""
CrowdSense - Phase 1 Test Suite: Data Ingestion, Integrity, and Density Map Verification
"""

from pathlib import Path

import numpy as np
import pandas as pd
import torch

from src.data.crowd_vision.density_map import generate_fixed_gaussian_density_map
from src.data.crowd_vision.ingest_qnrf import UCFQNRFDataset, create_synthetic_calibration_sample
from src.data.footfall.ingest_dublin import PROCESSED_DIR, RAW_DIR, load_locations

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestFootfallDataIngestion:
    """Tests for Engine 1: Dublin Pedestrian Footfall Ingestion."""

    def test_locations_file_integrity(self):
        """Verifies Dublin counter locations metadata schema and coordinate sanity."""
        loc_path = RAW_DIR / "dublin_counter_locations.csv"
        assert loc_path.exists(), f"Locations file missing at {loc_path}"

        df_loc = load_locations(loc_path)
        assert len(df_loc) >= 30, f"Expected at least 30 locations, found {len(df_loc)}"
        
        required_cols = ["counter_id", "location_name", "latitude", "longitude", "setup_date"]
        for col in required_cols:
            assert col in df_loc.columns, f"Missing required column: {col}"

        # Dublin coordinate bounds: Latitude ~53.34, Longitude ~-6.26
        valid_lats = df_loc["latitude"].dropna()
        valid_lons = df_loc["longitude"].dropna()
        assert (valid_lats >= 53.0).all() and (valid_lats <= 54.0).all(), "Invalid latitude coordinates for Dublin"
        assert (valid_lons >= -7.0).all() and (valid_lons <= -5.5).all(), "Invalid longitude coordinates for Dublin"

    def test_processed_footfall_dataset(self):
        """Verifies the processed parquet dataset contains 3 years of clean hourly data."""
        parquet_path = PROCESSED_DIR / "dublin_footfall_hourly.parquet"
        assert parquet_path.exists(), f"Processed parquet file missing at {parquet_path}"

        df = pd.read_parquet(parquet_path)
        assert len(df) >= 1000000, f"Expected >= 1,000,000 records, got {len(df):,}"
        
        expected_cols = ["timestamp", "location_name", "pedestrian_count"]
        for col in expected_cols:
            assert col in df.columns, f"Missing column in processed data: {col}"

        # Check timestamp type and continuity
        assert pd.api.types.is_datetime64_any_dtype(df["timestamp"])
        assert df["timestamp"].min() == pd.Timestamp("2023-01-01 00:00:00")
        assert df["timestamp"].max() == pd.Timestamp("2025-12-31 23:00:00")

        # Counts must be non-negative
        valid_counts = df["pedestrian_count"].dropna()
        assert (valid_counts >= 0).all(), "Found negative pedestrian counts"


class TestCrowdVisionDensityMap:
    """Tests for Engine 2: UCF-QNRF Density Map & Annotation Pipeline."""

    def test_density_map_count_conservation(self):
        """Verifies that integrating 2D Gaussian density map equals discrete head count."""
        image_shape = (400, 600)
        n_points = 25
        np.random.seed(42)
        points = np.column_stack([
            np.random.uniform(20, 580, size=n_points),
            np.random.uniform(20, 380, size=n_points)
        ])

        density = generate_fixed_gaussian_density_map(points, image_shape, sigma=12.0)
        
        assert density.shape == image_shape
        assert isinstance(density, np.ndarray)
        assert density.dtype == np.float32
        assert np.isclose(density.sum(), float(n_points), atol=1e-3), (
            f"Expected integrated density sum to equal {n_points}, got {density.sum()}"
        )

    def test_density_map_empty_points(self):
        """Verifies density map behavior when 0 heads are present."""
        image_shape = (200, 200)
        points = np.zeros((0, 2), dtype=np.float32)
        density = generate_fixed_gaussian_density_map(points, image_shape, sigma=10.0)
        assert density.shape == image_shape
        assert density.sum() == 0.0

    def test_density_map_boundary_clipping(self):
        """Verifies density map handles extreme coordinates gracefully without index errors."""
        image_shape = (100, 100)
        out_of_bounds_points = np.array([
            [-10.0, 50.0],
            [150.0, 50.0],
            [50.0, -20.0],
            [50.0, 120.0]
        ], dtype=np.float32)

        density = generate_fixed_gaussian_density_map(out_of_bounds_points, image_shape, sigma=5.0)
        assert density.shape == image_shape
        assert np.isclose(density.sum(), 4.0, atol=1e-3)

    def test_ucf_qnrf_dataset_loader(self, tmp_path):
        """Verifies PyTorch UCFQNRFDataset loading on synthetic sample images."""
        sample_dir = tmp_path / "sample_qnrf"
        create_synthetic_calibration_sample(sample_dir, n_samples=3)

        ds = UCFQNRFDataset(sample_dir, split="train", target_size=(256, 256))
        assert len(ds) == 3

        item = ds[0]
        assert "image" in item and "density_map" in item and "ground_truth_count" in item
        assert isinstance(item["image"], torch.Tensor)
        assert isinstance(item["density_map"], torch.Tensor)
        assert item["image"].shape == (3, 256, 256)
        assert item["density_map"].shape == (1, 256, 256)
        assert np.isclose(float(item["density_map"].sum()), item["ground_truth_count"], atol=1e-2)
