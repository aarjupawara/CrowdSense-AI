"""
CrowdSense Backend Tests - Personalized Comfort Assessment API Endpoints
"""

from fastapi.testclient import TestClient


def test_comfort_assessment_persona_differentiation(client: TestClient):
    """
    CRITICAL REQUIREMENT: Identical crowd conditions must yield divergent comfort recommendations
    tailored to each individual user persona.
    """
    # 1. Seed Persona A (Peaceful seeker)
    client.put("/api/v1/profiles/persona_peaceful", json={
        "user_id": "persona_peaceful",
        "overall_crowd_tolerance": "peaceful_only",
        "personal_space_preference": "needs_large_buffer"
    })

    # 2. Seed Persona B (Energetic extrovert)
    client.put("/api/v1/profiles/persona_lively", json={
        "user_id": "persona_lively",
        "overall_crowd_tolerance": "high_tolerance",
        "personal_space_preference": "tolerates_close"
    })

    # Common heavy crowd measurement: 2,450 pedestrians/hour on Grafton Street
    heavy_crowd_forecast = {
        "location_name": "Grafton Street",
        "forecasted_pedestrians": 2450.0,
        "confidence_interval_low": 2100.0,
        "confidence_interval_high": 2800.0,
        "unit": "pedestrians_per_hour"
    }

    # Evaluate Persona A
    res_a = client.post("/api/v1/comfort/assess", json={
        "user_id": "persona_peaceful",
        "destination_name": "Grafton Street",
        "footfall_forecast": heavy_crowd_forecast
    })
    assert res_a.status_code == 200
    data_a = res_a.json()

    # Evaluate Persona B
    res_b = client.post("/api/v1/comfort/assess", json={
        "user_id": "persona_lively",
        "destination_name": "Grafton Street",
        "footfall_forecast": heavy_crowd_forecast
    })
    assert res_b.status_code == 200
    data_b = res_b.json()

    # Assert Persona Divergence on Identical Crowd
    assert data_a["assessment_status"] == "may_exceed_preference"
    assert data_a["preference_match_score"] < 50

    assert data_b["assessment_status"] == "likely_comfortable"
    assert data_b["preference_match_score"] >= 85


def test_comfort_assessment_missing_evidence_honesty(client: TestClient):
    """Verifies that missing all crowd evidence returns INSUFFICIENT_DATA without hallucinating."""
    res = client.post("/api/v1/comfort/assess", json={
        "user_id": "user_no_evidence",
        "destination_name": "Unknown Quiet Corner"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["assessment_status"] == "insufficient_data"
    assert data["preference_match_score"] == 0
    assert len(data["unavailable_factors"]) > 0


def test_comfort_assessment_activity_override(client: TestClient):
    """Verifies activity-specific tolerance overrides baseline general tolerance."""
    # User is peaceful generally, but thrives in nightlife crowds
    client.put("/api/v1/profiles/user_activity_override", json={
        "user_id": "user_activity_override",
        "overall_crowd_tolerance": "peaceful_only",
        "activity_tolerances": {"nightlife": "high_tolerance"}
    })

    crowd_forecast = {
        "location_name": "Temple Bar",
        "forecasted_pedestrians": 2200.0,
        "unit": "pedestrians_per_hour"
    }

    res = client.post("/api/v1/comfort/assess", json={
        "user_id": "user_activity_override",
        "destination_name": "Temple Bar",
        "activity_type": "nightlife",
        "footfall_forecast": crowd_forecast
    })
    assert res.status_code == 200
    data = res.json()
    assert data["assessment_status"] == "likely_comfortable"
    assert "activity_specific_tolerance:nightlife" in data["factors_considered"]
