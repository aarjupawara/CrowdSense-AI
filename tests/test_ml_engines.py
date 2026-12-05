"""
CrowdSense - Phase 2 Test Suite: Machine Learning Engines Validation
Tests Footfall Feature Engineering, Zero-Leakage, Multi-Horizon Predictions, Predictor Service,
CSRNet Architecture, Density Maps, and Input Validation.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch
from PIL import Image

from src.evaluation.crowd_counting_metrics import calculate_crowd_metrics
from src.features.footfall_features import (
    build_calendar_features,
    create_chronological_splits,
    engineer_time_series_features,
)
from src.models.crowd_vision.csrnet import CSRNet
from src.models.crowd_vision.predict import CrowdVisionPredictor
from src.models.footfall.predict import FootfallPredictor

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestFootfallForecastingEngine:
    """Validation tests for Engine 1."""

    def test_calendar_features_bounds(self):
        """Verifies calendar feature derivation and cyclical bounds."""
        dates = pd.date_range("2024-01-01 00:00:00", periods=48, freq="h")
        df = pd.DataFrame({"timestamp": dates, "pedestrian_count": 100.0, "location_name": "TestCorridor"})
        
        df_feat = build_calendar_features(df)
        assert "hour_sin" in df_feat.columns and "hour_cos" in df_feat.columns
        assert df_feat["hour"].min() >= 0 and df_feat["hour"].max() <= 23
        assert (df_feat["hour_sin"] >= -1.0).all() and (df_feat["hour_sin"] <= 1.0).all()
        assert (df_feat["hour_cos"] >= -1.0).all() and (df_feat["hour_cos"] <= 1.0).all()

    def test_lag_features_zero_leakage(self):
        """Verifies lag features strictly reference past observations without future leakage."""
        dates = pd.date_range("2024-01-01 00:00:00", periods=250, freq="h")
        counts = np.arange(250, dtype=float)  # count equals index
        df = pd.DataFrame({"timestamp": dates, "pedestrian_count": counts, "location_name": "TestCorridor"})

        df_feat = engineer_time_series_features(df, include_targets=True)

        # lag_1h at index i must equal count at index i-1
        valid_idx = 180
        assert df_feat.loc[valid_idx, "lag_1h"] == counts[valid_idx - 1]
        assert df_feat.loc[valid_idx, "lag_2h"] == counts[valid_idx - 2]
        assert df_feat.loc[valid_idx, "lag_24h"] == counts[valid_idx - 24]
        assert df_feat.loc[valid_idx, "lag_168h"] == counts[valid_idx - 168]
        # target_h1 at index i must equal count at index i+1
        assert df_feat.loc[valid_idx, "target_h1"] == counts[valid_idx + 1]
        assert df_feat.loc[valid_idx, "target_h6"] == counts[valid_idx + 6]
        assert df_feat.loc[valid_idx, "target_h24"] == counts[valid_idx + 24]

    def test_chronological_splits_integrity(self):
        """Verifies strict non-overlapping temporal split boundaries."""
        dates = pd.date_range("2023-01-01 00:00:00", "2025-12-31 23:00:00", freq="h")
        df = pd.DataFrame({
            "timestamp": dates,
            "pedestrian_count": 500.0,
            "location_name": "SampleCorridor"
        })
        df_feat = engineer_time_series_features(df, include_targets=True)
        train_df, val_df, test_df = create_chronological_splits(df_feat, target_col="target_h1")

        assert train_df["timestamp"].max() < val_df["timestamp"].min()
        assert val_df["timestamp"].max() < test_df["timestamp"].min()

    def test_footfall_predictor_service_multi_horizon(self):
        """Verifies champion footfall model loading and multi-horizon inference contract."""
        predictor = FootfallPredictor()
        history = [400, 500, 600, 800, 1000, 1200]
        
        for h in [1, 3, 6, 12, 24]:
            res = predictor.predict_next_hours(
                location_name="Grafton st/Monsoon",
                current_timestamp="2025-11-05 12:00:00",
                recent_counts=history,
                horizon_hours=h
            )
            assert res["location_name"] == "Grafton st/Monsoon"
            assert res["horizon_hours"] == h
            assert res["forecasted_pedestrians"] >= 0.0
            assert "confidence_interval_low" in res
            assert "confidence_interval_high" in res
            assert res["confidence_interval_low"] <= res["forecasted_pedestrians"]
            assert res["confidence_interval_high"] >= res["forecasted_pedestrians"]
            assert res["uncertainty_method"] == "empirical_residual_quantiles_q10_q90"

    def test_missing_recent_readings_error(self):
        """Verifies clean validation error when no historical observations are provided."""
        predictor = FootfallPredictor()
        with pytest.raises(ValueError, match="recent_counts cannot be empty"):
            predictor.predict_next_hours(
                location_name="Grafton st/Monsoon",
                current_timestamp="2025-11-05 12:00:00",
                recent_counts=[]
            )


class TestCrowdVisionEngine:
    """Validation tests for Engine 2."""

    def test_csrnet_architecture_shapes(self):
        """Verifies CSRNet forward pass produces 1/8 spatial resolution density map."""
        model = CSRNet(load_pretrained_vgg=False)
        model.eval()

        # Input: batch of 2 images of size 256x256
        x = torch.randn(2, 3, 256, 256)
        with torch.no_grad():
            out = model(x)

        # Output resolution must be (B, 1, H/8, W/8) = (2, 1, 32, 32)
        assert out.shape == (2, 1, 32, 32)

    def test_crowd_metrics_calculation(self):
        """Verifies MAE, RMSE, and MAPE calculations."""
        actual = [50.0, 100.0, 150.0]
        predicted = [55.0, 90.0, 140.0]
        # Absolute errors: 5, 10, 10 -> Mean = 8.33
        m = calculate_crowd_metrics(actual, predicted)
        assert np.isclose(m["mae"], 8.33, atol=0.1)
        assert m["rmse"] >= m["mae"]

    def test_crowd_vision_predictor_service(self, tmp_path):
        """Verifies CrowdVisionPredictor with synthetic test image."""
        predictor = CrowdVisionPredictor()
        
        # Create a test PIL image
        img = Image.new("RGB", (320, 240), color=(120, 150, 180))
        img_path = tmp_path / "test_crowd.jpg"
        img.save(img_path)

        res = predictor.predict_image(img_path, target_size=(256, 256))
        assert "estimated_people_count" in res
        assert isinstance(res["estimated_people_count"], int)
        assert res["estimated_people_count"] >= 0
        assert res["density_heatmap_base64"].startswith("data:image/png;base64,")
        assert res["original_dimensions"] == {"width": 320, "height": 240}
        assert "disclaimer" in res

    def test_crowd_vision_invalid_input(self):
        """Verifies error handling on unsupported or invalid input formats."""
        predictor = CrowdVisionPredictor()
        with pytest.raises((ValueError, TypeError)):
            predictor.predict_image(12345)
