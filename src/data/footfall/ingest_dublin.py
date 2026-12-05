"""
CrowdSense - Engine 1: Dublin City Centre Pedestrian Footfall Ingestion & Normalization Pipeline

Source: Smart Dublin / Dublin City Council (data.smartdublin.ie via data.gov.ie)
License: Creative Commons Attribution 4.0 (CC-BY 4.0)
Attribution: Contains Irish Public Sector Data licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence.
"""

import hashlib
import logging
import urllib.request
from pathlib import Path

import pandas as pd

# Configure Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("FootfallIngestion")

# Base Directory Resolution
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "footfall"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "footfall"

# Official Data Sources from data.gov.ie / data.smartdublin.ie
DATA_SOURCES = {
    "locations": {
        "url": "https://data.smartdublin.ie/dataset/cc421859-1f4f-43f6-b349-f4ca0e1c60fa/resource/215d83bd-003d-4c1a-ac0d-b1132661746c/download/dublin-city-centre-footfall-counter-locations-18072023.csv",
        "filename": "dublin_counter_locations.csv",
        "description": "Counter location metadata with coordinates (Lat/Lon) and install dates"
    },
    "counts_2023": {
        "url": "https://data.smartdublin.ie/dataset/cc421859-1f4f-43f6-b349-f4ca0e1c60fa/resource/0d0f0de2-d82d-404e-8da2-d238de985532/download/pedestrian-counts-1-jan-31-december-2023.csv",
        "filename": "dublin_footfall_2023.csv",
        "description": "Hourly pedestrian counts across central Dublin (Jan 1 - Dec 31, 2023)"
    },
    "counts_2024": {
        "url": "https://data.smartdublin.ie/dataset/cc421859-1f4f-43f6-b349-f4ca0e1c60fa/resource/49a7c9a7-715e-4284-b1f4-05f03cd07ddb/download/pedestrian-counts-1-jan-31-december-2024.csv",
        "filename": "dublin_footfall_2024.csv",
        "description": "Hourly pedestrian counts across central Dublin (Jan 1 - Dec 31, 2024)"
    },
    "counts_2025": {
        "url": "https://data.smartdublin.ie/dataset/cc421859-1f4f-43f6-b349-f4ca0e1c60fa/resource/ca145381-cedf-475a-9b96-6e43b76c8a98/download/pedestrian-counts-1-jan-31-december-2025.csv",
        "filename": "dublin_footfall_2025.csv",
        "description": "Hourly pedestrian counts across central Dublin (Jan 1 - Dec 31, 2025)"
    }
}


def compute_sha256(filepath: Path) -> str:
    """Computes the SHA-256 checksum of a file for data provenance and verification."""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def download_resource(key: str, force: bool = False) -> tuple[Path, str]:
    """Downloads an official Dublin footfall resource if not already present."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    meta = DATA_SOURCES[key]
    dest_path = RAW_DIR / meta["filename"]

    if dest_path.exists() and not force:
        checksum = compute_sha256(dest_path)
        logger.info(f"Resource '{key}' already exists: {dest_path.name} (SHA-256: {checksum[:12]}...)")
        return dest_path, checksum

    logger.info(f"Downloading {key} from {meta['url']} -> {dest_path.name}...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CrowdSense/1.0"}
    req = urllib.request.Request(meta["url"], headers=headers)
    
    with urllib.request.urlopen(req, timeout=60) as response, open(dest_path, "wb") as out_file:
        while chunk := response.read(65536):
            out_file.write(chunk)

    checksum = compute_sha256(dest_path)
    logger.info(f"Successfully downloaded {dest_path.name} ({dest_path.stat().st_size:,} bytes, SHA-256: {checksum})")
    return dest_path, checksum


def load_locations(locations_path: Path) -> pd.DataFrame:
    """Parses and standardizes the Dublin counter locations metadata."""
    df_loc = pd.read_csv(locations_path)
    # Expected columns: ['_id', 'Counter Locations', 'Eco-Visio Oupput', 'Latitude', 'Longitude', 'Setup Date', 'User Type']
    df_loc = df_loc.rename(columns={
        "_id": "counter_id",
        "Counter Locations": "location_name",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "Setup Date": "setup_date"
    })
    df_loc["location_name"] = df_loc["location_name"].str.strip()
    logger.info(f"Loaded {len(df_loc)} counter locations.")
    return df_loc[["counter_id", "location_name", "latitude", "longitude", "setup_date"]]


def parse_dublin_counts_file(filepath: Path) -> pd.DataFrame:
    """
    Parses a wide-format Dublin pedestrian count CSV into standardized long format.
    Handles irregular column notations and cleans sensor statuses.
    """
    logger.info(f"Parsing counts file: {filepath.name}...")
    df = pd.read_csv(filepath, low_memory=False)

    if "Time" not in df.columns:
        raise ValueError(f"Expected 'Time' column in {filepath.name}, found: {list(df.columns[:5])}")

    # Standardize Timestamp
    # Dublin timestamps are usually in DD/MM/YYYY HH:MM format
    df["timestamp"] = pd.to_datetime(df["Time"], format="%d/%m/%Y %H:%M", errors="coerce")
    
    # Check for invalid timestamps
    invalid_ts_count = df["timestamp"].isna().sum()
    if invalid_ts_count > 0:
        logger.warning(f"{invalid_ts_count} rows with unparseable timestamps found. Dropping invalid rows.")
        df = df.dropna(subset=["timestamp"])

    df = df.drop(columns=["Time"])

    # Identify count columns (excluding non-sensor or auxiliary columns)
    count_cols = [c for c in df.columns if c != "timestamp"]
    
    # We want TOTAL counts for each main counter (ignoring directional 'IN' / 'OUT' splits for uniform total footfall)
    # Total count columns do not end with ' IN', ' OUT', ' East', ' West'
    total_cols = []
    directional_suffixes = (" IN", " OUT", " Pedestrian IN", " Pedestrian OUT", " Peds IN", " Peds OUT")
    for c in count_cols:
        c_clean = c.strip()
        if not (c_clean.endswith(directional_suffixes) or
                "Channel 1 IN" in c_clean or "Channel 2 OUT" in c_clean):
            total_cols.append(c)

    logger.info(f"Identified {len(total_cols)} total counter columns out of {len(count_cols)} total sensor streams.")

    # Melt from wide to long format
    df_long = pd.melt(
        df[["timestamp"] + total_cols],
        id_vars=["timestamp"],
        value_vars=total_cols,
        var_name="raw_location_name",
        value_name="pedestrian_count"
    )

    # Clean location names (remove supplier notes, decommission warnings)
    df_long["location_name"] = df_long["raw_location_name"].str.replace(r"\(.*?\)", "", regex=True).str.strip()
    
    # Clean pedestrian counts
    df_long["pedestrian_count"] = pd.to_numeric(df_long["pedestrian_count"], errors="coerce")
    
    # Sort chronologically by location
    df_long = df_long.sort_values(by=["location_name", "timestamp"]).reset_index(drop=True)
    return df_long


def run_dublin_ingestion(force_download: bool = False) -> pd.DataFrame:
    """Executes the complete ingestion and normalization pipeline for Dublin Footfall."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    
    # 1. Download official resources
    loc_file, _loc_hash = download_resource("locations", force=force_download)
    cnt_2023_file, _cnt_2023_hash = download_resource("counts_2023", force=force_download)
    cnt_2024_file, _cnt_2024_hash = download_resource("counts_2024", force=force_download)
    cnt_2025_file, _cnt_2025_hash = download_resource("counts_2025", force=force_download)

    # 2. Parse locations
    _df_locations = load_locations(loc_file)

    # 3. Parse and combine count years
    df_2023 = parse_dublin_counts_file(cnt_2023_file)
    df_2024 = parse_dublin_counts_file(cnt_2024_file)
    df_2025 = parse_dublin_counts_file(cnt_2025_file)

    df_combined = pd.concat([df_2023, df_2024, df_2025], ignore_index=True)
    df_combined = df_combined.drop_duplicates(subset=["timestamp", "location_name"]).sort_values(by=["location_name", "timestamp"])

    # 4. Save normalized dataset
    out_parquet = PROCESSED_DIR / "dublin_footfall_hourly.parquet"
    out_csv = PROCESSED_DIR / "dublin_footfall_sample.csv"
    
    df_combined.to_parquet(out_parquet, index=False)
    # Save a small sample for rapid human inspection
    df_combined.head(5000).to_csv(out_csv, index=False)
    
    logger.info(f"Ingestion complete: {len(df_combined):,} hourly records saved to {out_parquet.name}")
    logger.info(f"Unique locations tracked: {df_combined['location_name'].nunique()}")
    logger.info(f"Date range: {df_combined['timestamp'].min()} to {df_combined['timestamp'].max()}")
    
    return df_combined


if __name__ == "__main__":
    run_dublin_ingestion()
