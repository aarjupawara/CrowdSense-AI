"""
CrowdSense Backend - Destination and Location Service
Provides verified metadata for Dublin pedestrian counters and city destinations.
Strictly separates supported sensor locations from unsupported city venues.
"""

import csv
import logging
from typing import Any

from backend.app.core.config import get_settings
from backend.app.core.exceptions import LocationNotFoundException

logger = logging.getLogger("DestinationService")


class DestinationService:
    """Manages verified Dublin destinations and pedestrian sensor corridors."""

    def __init__(self):
        self.settings = get_settings()
        self._destinations: list[dict[str, Any]] = []
        self._load_destinations()

    def _load_destinations(self) -> None:
        """Loads official Dublin counter location metadata."""
        meta_csv = self.settings.DATA_DIRECTORY / "raw" / "footfall" / "dublin_counter_locations.csv"
        if not meta_csv.exists():
            logger.warning(f"Counter metadata CSV not found at {meta_csv}.")
            return

        try:
            with open(meta_csv, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Clean coordinates and fields
                    try:
                        lat = float(row.get("Latitude", 0.0))
                        lon = float(row.get("Longitude", 0.0))
                    except ValueError:
                        lat, lon = 0.0, 0.0

                    counter_id = str(row.get("_id", "")).strip()
                    display_name = row.get("Counter Locations", "").strip()
                    sensor_channel = row.get("Eco-Visio Oupput", "").strip()
                    setup_date = row.get("Setup Date", "").strip()

                    dest_item = {
                        "destination_id": counter_id,
                        "name": display_name,
                        "sensor_channel_name": sensor_channel,
                        "latitude": lat,
                        "longitude": lon,
                        "city": "Dublin",
                        "country": "Ireland",
                        "setup_date": setup_date,
                        "has_live_sensor": False,  # Historical sensor stream up to Dec 2025
                        "has_historical_data": True,
                        "data_freshness": "Historical archive (2023-01-01 to 2025-12-31)",
                        "supported_for_forecast": True,
                        "data_source": "Smart Dublin Open Data (CC-BY 4.0)"
                    }
                    self._destinations.append(dest_item)
            logger.info(f"Loaded {len(self._destinations)} verified Dublin destinations.")
        except (csv.Error, OSError) as e:
            logger.error(f"Error reading counter locations: {e}")

    def list_destinations(self) -> list[dict[str, Any]]:
        """Returns all verified destinations."""
        return self._destinations

    def get_destination(self, destination_id: str) -> dict[str, Any]:
        """Retrieves a single destination by ID."""
        for d in self._destinations:
            if d["destination_id"] == destination_id:
                return d
        raise LocationNotFoundException(f"Destination ID '{destination_id}'")

    def search_destinations(self, query: str) -> list[dict[str, Any]]:
        """Filters destinations matching query substring."""
        q = query.strip().lower()
        if not q:
            return self._destinations
        return [
            d for d in self._destinations
            if q in d["name"].lower() or q in d["sensor_channel_name"].lower()
        ]

    def is_supported_location(self, name: str) -> bool:
        """Checks if a location string matches any known sensor corridor."""
        name_clean = name.strip().lower()
        for d in self._destinations:
            if (name_clean == d["name"].lower() or 
                name_clean == d["sensor_channel_name"].lower() or
                name_clean in d["sensor_channel_name"].lower()):
                return True
        return False

    def resolve_sensor_name(self, name: str) -> str:
        """Maps user destination string to official sensor channel name."""
        name_clean = name.strip().lower()
        for d in self._destinations:
            if name_clean == d["name"].lower():
                return d["sensor_channel_name"]
            if name_clean == d["sensor_channel_name"].lower():
                return d["sensor_channel_name"]
            if name_clean in d["name"].lower() or name_clean in d["sensor_channel_name"].lower():
                return d["sensor_channel_name"]
        return name


_destination_service_instance: DestinationService | None = None


def get_destination_service() -> DestinationService:
    """Singleton getter for DestinationService."""
    global _destination_service_instance
    if _destination_service_instance is None:
        _destination_service_instance = DestinationService()
    return _destination_service_instance
