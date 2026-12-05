# CrowdSense — Data Catalog & Provenance Documentation

This document records the official source, licensing, schema, checksums, and preprocessing protocols for all datasets powering **CrowdSense**.

---

## 1. Engine 1: Dublin City Centre Pedestrian Footfall Counters

- **Official Source:** Smart Dublin / Dublin City Council via Ireland Open Data Portal ([data.gov.ie/dataset/dublin-city-centre-footfall-counters](https://data.gov.ie/dataset/dublin-city-centre-footfall-counters))
- **License:** Creative Commons Attribution 4.0 International ([CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/))
- **Attribution Statement:** *Contains Irish Public Sector Data licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence.*
- **Collection Method:** 24/7 continuous pedestrian monitoring using automatic PYRO-Box infrared sensors installed across central Dublin.
- **Acquisition Timestamp:** November 2026
- **Dataset Frequency:** Hourly interval counts.

### Verified File Checksums (SHA-256)
| File | Size (Bytes) | SHA-256 Checksum | Description |
|---|---|---|---|
| `dublin_counter_locations.csv` | 4,021 | `4bdf7a848070896b0a2dc00d8216e00de7e7a3b3e5ccb260942162c401acbe08` | Counter locations, Lat/Lon coordinates, setup dates (34 locations) |
| `dublin_footfall_2023.csv` | 3,152,396 | `55c93c30ce1b69c320cc9813d4aba89d067d00862b05073cab29f3ea6388d969` | Hourly counts across central Dublin (Jan 1, 2023 – Dec 31, 2023) |
| `dublin_footfall_2024.csv` | 2,930,924 | `4d1eb3e0055e1211b6c5b584eb5fba4799681cc7f200dde12ae74834e3b055f8` | Hourly counts across central Dublin (Jan 1, 2024 – Dec 31, 2024, Leap Year) |
| `dublin_footfall_2025.csv` | 2,624,121 | `e6238b27f6470e2fd6000d9dc030633845ae168ee06ed63246ab5d1fd6e32ad1` | Hourly counts across central Dublin (Jan 1, 2025 – Dec 31, 2025) |
| `dublin_footfall_hourly.parquet`| 3,292,845| `dae4e18e10eacd521816ba06da4cb2e214b83a2f6294eef64165f831ea944b17` | Normalized 3-year hourly dataset across 41 locations |

### Processed Dataset Specification
- **Storage Path:** `data/processed/footfall/dublin_footfall_hourly.parquet`
- **Total Records:** 1,052,064 hourly observations
- **Date Range:** 2023-01-01 00:00:00 to 2025-12-31 23:00:00 (3 complete continuous years)
- **Unique Locations Tracked:** 41 locations
- **High-Coverage Benchmark Streets:**
  - *Grafton Street (CompuB / Monsoon)*: 99.99% valid hourly observations (26,301+ hours)
  - *Aston Quay / Fitzgeralds*: 99.99% valid hourly observations (26,301 hours)
  - *Capel Street / Mary Street*: 99.99% valid hourly observations (26,301 hours)
  - *College Green / Bank of Ireland*: 99.70% valid hourly observations (26,225 hours)

### Target Variables & Semantics
- `timestamp`: UTC datetime (hourly start interval).
- `location_name`: Standardized street/junction descriptor.
- `pedestrian_count`: Total number of pedestrians passing the sensor during that hour.
- *Measurement Note:* Footfall represents directional or bi-directional passersby; it is not physical indoor occupancy.

---

## 2. Engine 2: UCF-QNRF Crowd Counting Benchmark

- **Official Source:** Center for Research in Computer Vision (CRCV), University of Central Florida ([crcv.ucf.edu/research/data-sets/ucf-qnrf](https://www.crcv.ucf.edu/research/data-sets/ucf-qnrf/))
- **Reference:** Idrees et al., *"Composition Loss for Counting, Density Map Estimation and Localization in Dense Crowds"*, ECCV 2018.
- **License / Terms:** Educational and research purposes.
- **Dataset Composition:**
  - Total Images: 1,535 high-resolution unconstrained crowd photographs.
  - Training Set: 1,201 images.
  - Test Set: 334 images.
  - Total Annotations: 1,251,642 head dot coordinates.
  - Average Resolution: ~2013 × 2902 pixels.
  - Count Range: 49 to 12,865 people per image (mean: 815).

### Annotation & Density Map Specifications
- Raw annotations are stored in MATLAB format (`img_xxxx_ann.mat`) under key `annPoints` with `(x, y)` float coordinates.
- Continuous density maps are generated via normalized 2D Gaussian kernels:
  $$\mathcal{D}(p) = \sum_{i=1}^N \frac{1}{2\pi\sigma_i^2} \exp\left(-\frac{\|p - x_i\|^2}{2\sigma_i^2}\right)$$
  ensuring:
  $$\iint \mathcal{D}(x, y) \, dx \, dy \approx N$$
- Training images are memory-managed by resizing to fixed aspect ratios (e.g. 768 × 1024) or extracting $512 \times 512$ patches.
- *Calibration Subset:* A synthetic calibration set with identical coordinate schemas is located in `data/interim/crowd_images/sample_qnrf/` for automated CI/CD and unit testing without network dependencies.
