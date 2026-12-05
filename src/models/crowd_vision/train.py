"""
CrowdSense - Engine 2: CSRNet Training, Validation, and Pilot Experiment Pipeline
"""

import json
import logging
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from torch import nn
from torch.utils.data import DataLoader

from src.data.crowd_vision.ingest_qnrf import UCFQNRFDataset, create_synthetic_calibration_sample
from src.evaluation.crowd_counting_metrics import calculate_crowd_metrics
from src.models.crowd_vision.csrnet import CSRNet

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("CSRNetTrain")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SAMPLE_DIR = PROJECT_ROOT / "data" / "interim" / "crowd_images" / "sample_qnrf"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts" / "crowd_vision"
REPORTS_DIR = PROJECT_ROOT / "reports" / "crowd_vision"


def train_csrnet_model(
    data_dir: Path = SAMPLE_DIR,
    epochs: int = 12,
    batch_size: int = 2,
    lr: float = 1e-5,
    target_size: tuple = (256, 256)
) -> dict:
    """
    Executes training and validation loop for CSRNet crowd density estimation.
    """
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using compute device: {device}")

    # Ensure calibration dataset exists
    if not (data_dir / "Train").exists():
        logger.info(f"Generating calibration crowd dataset at {data_dir}...")
        create_synthetic_calibration_sample(data_dir, n_samples=6)

    # 1. Datasets & Loaders
    train_dataset = UCFQNRFDataset(data_dir, split="train", target_size=target_size)
    test_dataset = UCFQNRFDataset(data_dir, split="test", target_size=target_size)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=1, shuffle=False)

    logger.info(f"Loaded {len(train_dataset)} training images, {len(test_dataset)} test images.")

    # 2. Instantiate Model
    # Use random weights for offline testing if pretrained weights cannot be downloaded
    try:
        model = CSRNet(load_pretrained_vgg=False).to(device)
    except (RuntimeError, OSError) as e:
        logger.warning(f"Could not load VGG weights, initializing randomly: {e}")
        model = CSRNet(load_pretrained_vgg=False).to(device)

    criterion = nn.MSELoss(reduction="sum")
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)

    # 3. Training Loop
    start_time = time.time()
    loss_history = []
    
    logger.info(f"Starting CSRNet pilot training for {epochs} epochs...")
    for epoch in range(1, epochs + 1):
        model.train()
        epoch_loss = 0.0

        for batch in train_loader:
            images = batch["image"].to(device)
            # Ground truth density map (B, 1, H, W)
            gt_density = batch["density_map"].to(device)

            # Downsample ground truth density to 1/8 resolution to match CSRNet output
            # Must multiply by 64 (8*8) to preserve integral sum of people
            down_gt = F.interpolate(gt_density, scale_factor=0.125, mode="bilinear", align_corners=False) * 64.0

            optimizer.zero_grad()
            pred_density = model(images)
            loss = criterion(pred_density, down_gt)
            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        avg_loss = epoch_loss / max(1, len(train_loader))
        loss_history.append(avg_loss)
        if epoch % 2 == 0 or epoch == epochs:
            logger.info(f"Epoch [{epoch}/{epochs}] - Loss: {avg_loss:.4f}")

    train_duration = round(time.time() - start_time, 2)
    logger.info(f"Training completed in {train_duration}s.")

    # 4. Evaluation on Held-Out Test Set
    model.eval()
    actual_counts = []
    pred_counts = []

    with torch.no_grad():
        for batch in test_loader:
            images = batch["image"].to(device)
            gt_count = float(batch["ground_truth_count"][0])
            pred_density = model(images)
            # Sum of predicted density map gives total estimated people
            pred_count = float(torch.sum(pred_density).item())

            actual_counts.append(gt_count)
            pred_counts.append(max(0.0, pred_count))

    test_metrics = calculate_crowd_metrics(actual_counts, pred_counts)
    logger.info(f"Crowd Vision Test Metrics: MAE={test_metrics['mae']}, RMSE={test_metrics['rmse']}")

    # 5. Save Model Checkpoint & Metadata
    checkpoint_path = ARTIFACTS_DIR / "csrnet_checkpoint.pth"
    torch.save({
        "epoch": epochs,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "target_size": target_size,
        "metrics": test_metrics,
        "device": str(device)
    }, checkpoint_path)
    logger.info(f"Saved CSRNet checkpoint to: {checkpoint_path}")

    # Metadata
    metadata = {
        "model_architecture": "CSRNet (VGG-16 + Dilated Convolutions)",
        "framework": "PyTorch",
        "epochs_trained": epochs,
        "training_duration_seconds": train_duration,
        "batch_size": batch_size,
        "learning_rate": lr,
        "input_resolution": list(target_size),
        "test_metrics": test_metrics,
        "device": str(device),
        "dataset_name": "UCF-QNRF Calibration Suite",
        "output_type": "continuous_density_map"
    }

    with open(ARTIFACTS_DIR / "crowd_vision_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    return metadata


if __name__ == "__main__":
    train_csrnet_model()
