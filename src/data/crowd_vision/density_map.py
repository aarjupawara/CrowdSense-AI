"""
CrowdSense - Engine 2: Density Map Generation and Annotation Utilities for UCF-QNRF

Converts point head annotations (from .mat or coordinate lists) into continuous 2D ground truth
density maps using 2D Gaussian filtering, satisfying:
    integral(density_map) == total_head_count
"""

import logging

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import KDTree

logger = logging.getLogger("DensityMapGen")


def generate_fixed_gaussian_density_map(
    points: np.ndarray,
    image_shape: tuple[int, int],
    sigma: float = 15.0
) -> np.ndarray:
    """
    Generates a 2D crowd density map with fixed Gaussian bandwidth.
    
    Args:
        points: (N, 2) array containing [x, y] coordinates (column, row).
        image_shape: (H, W) tuple of image dimensions.
        sigma: Standard deviation of the Gaussian kernel in pixels.
        
    Returns:
        density_map: (H, W) float32 numpy array where sum(density_map) ~= len(points).
    """
    h, w = image_shape
    density = np.zeros((h, w), dtype=np.float32)
    
    if len(points) == 0:
        return density

    # Round coordinates to discrete pixel grid and clip to boundaries
    pts = np.asarray(points, dtype=np.float32)
    xs = np.clip(np.round(pts[:, 0]).astype(int), 0, w - 1)
    ys = np.clip(np.round(pts[:, 1]).astype(int), 0, h - 1)

    # Accumulate discrete head impulses
    for x, y in zip(xs, ys):
        density[y, x] += 1.0

    # Apply 2D Gaussian smoothing
    density_map = gaussian_filter(density, sigma=sigma, mode="constant")
    
    # Normalize to preserve exact count conservation
    sum_density = density_map.sum()
    if sum_density > 0:
        density_map = density_map * (len(points) / sum_density)

    return density_map.astype(np.float32)


def generate_knn_adaptive_density_map(
    points: np.ndarray,
    image_shape: tuple[int, int],
    k: int = 3,
    beta: float = 0.3,
    min_sigma: float = 4.0,
    max_sigma: float = 25.0
) -> np.ndarray:
    """
    Generates a geometry-adaptive density map using k-nearest neighbor distance.
    Commonly used for high-density crowd benchmarks (UCF-QNRF, ShanghaiTech Part A).
    
    sigma_i = beta * (average distance to k nearest neighbors)
    """
    h, w = image_shape
    density = np.zeros((h, w), dtype=np.float32)
    n_points = len(points)
    
    if n_points == 0:
        return density
    
    if n_points < (k + 1):
        # Fall back to fixed Gaussian if fewer points than k
        return generate_fixed_gaussian_density_map(points, image_shape, sigma=15.0)

    tree = KDTree(points)
    # Query k+1 nearest neighbors (the first neighbor is the point itself)
    distances, _ = tree.query(points, k=k+1)
    
    # Compute mean distance to k nearest neighbors
    mean_dists = np.mean(distances[:, 1:], axis=1)

    pts = np.asarray(points, dtype=np.float32)
    xs = np.clip(np.round(pts[:, 0]).astype(int), 0, w - 1)
    ys = np.clip(np.round(pts[:, 1]).astype(int), 0, h - 1)

    for i in range(n_points):
        x, y = xs[i], ys[i]
        sigma = np.clip(beta * mean_dists[i], min_sigma, max_sigma)
        
        # Local Gaussian kernel patch to optimize computation
        r = int(np.ceil(3 * sigma))
        x1 = max(0, x - r)
        x2 = min(w, x + r + 1)
        y1 = max(0, y - r)
        y2 = min(h, y + r + 1)
        
        xx, yy = np.meshgrid(np.arange(x1, x2), np.arange(y1, y2))
        kernel = np.exp(-((xx - x)**2 + (yy - y)**2) / (2 * sigma**2))
        kernel_sum = kernel.sum()
        if kernel_sum > 0:
            density[y1:y2, x1:x2] += kernel / kernel_sum

    return density.astype(np.float32)


def parse_mat_annotation(mat_path: str) -> np.ndarray:
    """
    Loads head point annotations from UCF-QNRF MATLAB .mat file.
    UCF-QNRF .mat files contain 'annPoints' variable with (x, y) coordinates.
    """
    from scipy.io import loadmat
    mat = loadmat(mat_path)
    if "annPoints" in mat:
        points = mat["annPoints"]
    elif "image_info" in mat: # ShanghaiTech style
        points = mat["image_info"][0, 0][0, 0][0]
    else:
        raise KeyError(f"Could not find 'annPoints' or known annotation key in {mat_path}. Keys: {list(mat.keys())}")
    
    return np.asarray(points, dtype=np.float32)
