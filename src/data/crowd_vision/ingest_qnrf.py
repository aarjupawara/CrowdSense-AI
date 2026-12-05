"""
CrowdSense - Engine 2: UCF-QNRF Dataset Ingestion, Inspection, and PyTorch Dataset Pipeline

Reference:
Idrees et al., "Composition Loss for Counting, Density Map Estimation and Localization in Dense Crowds", ECCV 2018.
Dataset: UCF-QNRF (1,535 images: 1,201 Train / 334 Test, ~1.25M annotations).
"""

import logging
from pathlib import Path
from typing import Any

import numpy as np
import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms

from src.data.crowd_vision.density_map import (
    generate_fixed_gaussian_density_map,
    parse_mat_annotation,
)

logger = logging.getLogger("QNRFIngestion")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
RAW_QNRF_DIR = PROJECT_ROOT / "data" / "raw" / "crowd_images" / "UCF-QNRF_ECCV18"
PROCESSED_QNRF_DIR = PROJECT_ROOT / "data" / "processed" / "crowd_images"


class UCFQNRFDataset(Dataset):
    """
    PyTorch Dataset for UCF-QNRF Crowd Counting Benchmark.
    Loads raw crowd images, crops/resizes appropriately, and pairs with ground-truth density maps.
    """

    def __init__(
        self,
        root_dir: Path,
        split: str = "train",
        target_size: tuple[int, int] | None = (768, 1024),
        sigma: float = 15.0,
        transform: Any | None = None,
    ):
        """
        Args:
            root_dir: Path containing 'Train' and/or 'Test' folders.
            split: 'train' or 'test'.
            target_size: Optional (H, W) to resize large unconstrained images for batch training.
            sigma: Gaussian kernel bandwidth for density maps.
            transform: PyTorch image transformations.
        """
        self.root_dir = Path(root_dir)
        self.split_dir = self.root_dir / ("Train" if split.lower() == "train" else "Test")
        self.target_size = target_size
        self.sigma = sigma
        self.transform = transform or transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

        # Discover images
        self.image_paths = sorted(list(self.split_dir.glob("*.jpg")) + list(self.split_dir.glob("*.png")))
        logger.info(f"Initialized UCFQNRFDataset [{split.upper()}]: Found {len(self.image_paths)} images in {self.split_dir}")

    def __len__(self) -> int:
        return len(self.image_paths)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        img_path = self.image_paths[idx]
        mat_path = img_path.with_name(img_path.stem + "_ann.mat")

        # Load RGB image
        img = Image.open(img_path).convert("RGB")
        orig_w, orig_h = img.size

        # Parse ground-truth coordinates
        if mat_path.exists():
            points = parse_mat_annotation(str(mat_path))
        else:
            points = np.zeros((0, 2), dtype=np.float32)

        # Scale points if target size is defined
        if self.target_size is not None:
            target_h, target_w = self.target_size
            scale_x = target_w / orig_w
            scale_y = target_h / orig_h
            img = img.resize((target_w, target_h), Image.Resampling.BILINEAR)
            if len(points) > 0:
                scaled_points = points.copy()
                scaled_points[:, 0] *= scale_x
                scaled_points[:, 1] *= scale_y
            else:
                scaled_points = points
            current_shape = (target_h, target_w)
        else:
            scaled_points = points
            current_shape = (orig_h, orig_w)

        # Generate ground truth density map
        density_map = generate_fixed_gaussian_density_map(
            scaled_points,
            image_shape=current_shape,
            sigma=self.sigma
        )

        img_tensor = self.transform(img)
        density_tensor = torch.from_numpy(density_map).unsqueeze(0)  # Shape (1, H, W)

        return {
            "image": img_tensor,
            "density_map": density_tensor,
            "ground_truth_count": float(len(points)),
            "image_path": str(img_path),
            "original_shape": (orig_h, orig_w),
        }


def create_synthetic_calibration_sample(dest_dir: Path, n_samples: int = 5) -> None:
    """
    Creates a small synthetic crowd test suite with known ground-truth dot annotations.
    Used for unit testing data pipelines, model architecture verification, and CI runs
    without requiring the full 4GB dataset download.
    """
    from scipy.io import savemat

    for split in ["Train", "Test"]:
        split_dir = dest_dir / split
        split_dir.mkdir(parents=True, exist_ok=True)
        count = n_samples if split == "Train" else 2

        for i in range(1, count + 1):
            w, h = 640, 480
            # Create a blank RGB image with simulated background texture
            arr = np.random.randint(40, 180, (h, w, 3), dtype=np.uint8)
            img = Image.fromarray(arr)
            img_path = split_dir / f"img_{i:04d}.jpg"
            img.save(img_path, quality=90)

            # Generate random head points
            n_heads = np.random.randint(15, 80)
            xs = np.random.uniform(20, w - 20, size=(n_heads, 1))
            ys = np.random.uniform(20, h - 20, size=(n_heads, 1))
            points = np.hstack([xs, ys])

            # Save matching .mat annotation
            mat_path = split_dir / f"img_{i:04d}_ann.mat"
            savemat(mat_path, {"annPoints": points})

    logger.info(f"Generated synthetic calibration dataset in {dest_dir}")


def inspect_qnrf_dataset(root_dir: Path) -> dict[str, Any]:
    """
    Audits an existing UCF-QNRF installation and reports split counts, image dimensions,
    and annotation count statistics.
    """
    root = Path(root_dir)
    train_dir = root / "Train"
    test_dir = root / "Test"

    stats = {
        "installed": False,
        "train_images": 0,
        "test_images": 0,
        "total_annotations": 0,
        "min_count": float("inf"),
        "max_count": 0,
        "mean_count": 0.0,
    }

    if not (train_dir.exists() and test_dir.exists()):
        logger.warning(f"UCF-QNRF directories not found at: {root}")
        return stats

    train_imgs = list(train_dir.glob("*.jpg"))
    test_imgs = list(test_dir.glob("*.jpg"))
    stats["installed"] = True
    stats["train_images"] = len(train_imgs)
    stats["test_images"] = len(test_imgs)

    counts = []
    for img_p in (train_imgs + test_imgs)[:50]: # Sample first 50 to avoid slow I/O
        mat_p = img_p.with_name(img_p.stem + "_ann.mat")
        if mat_p.exists():
            pts = parse_mat_annotation(str(mat_p))
            counts.append(len(pts))

    if counts:
        stats["min_count"] = int(np.min(counts))
        stats["max_count"] = int(np.max(counts))
        stats["mean_count"] = float(np.mean(counts))

    logger.info(f"Audit Summary for UCF-QNRF: {stats}")
    return stats
