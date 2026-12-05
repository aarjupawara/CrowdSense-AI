"""
CrowdSense - Engine 2: Crowd Vision Inference & Density Map Visualization Pipeline
Provides a production inference service that accepts crowd images and returns estimated counts
plus a visual heatmap overlay for web and API consumers.
"""

import base64
import io
import logging
from pathlib import Path
from typing import Any

import matplotlib
import torch
from PIL import Image
from torchvision import transforms

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.models.crowd_vision.csrnet import CSRNet

logger = logging.getLogger("CrowdVisionPredictor")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_WEIGHTS = PROJECT_ROOT / "artifacts" / "crowd_vision" / "csrnet_checkpoint.pth"
METADATA_PATH = PROJECT_ROOT / "artifacts" / "crowd_vision" / "crowd_vision_metadata.json"


class CrowdVisionPredictor:
    """
    Production-grade inference service for computer vision crowd counting.
    Loads CSRNet PyTorch weights and generates both person counts and colored density heatmaps.
    """

    def __init__(self, checkpoint_path: Path | None = None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.checkpoint_path = checkpoint_path or DEFAULT_WEIGHTS

        logger.info(f"Initializing CrowdVisionPredictor on device: {self.device}")
        self.model = CSRNet(load_pretrained_vgg=False)

        if self.checkpoint_path.exists():
            checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
            if "model_state_dict" in checkpoint:
                self.model.load_state_dict(checkpoint["model_state_dict"])
            else:
                self.model.load_state_dict(checkpoint)
            logger.info(f"Loaded CSRNet weights from {self.checkpoint_path.name}")
        else:
            logger.warning(f"No checkpoint found at {self.checkpoint_path}. Using unweighted CSRNet backbone.")

        self.model.to(self.device)
        self.model.eval()

        self.transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def predict_image(
        self,
        image_input: str | Path | Image.Image | bytes,
        target_size: tuple = (512, 512),
        generate_heatmap: bool = True
    ) -> dict[str, Any]:
        """
        Estimates the visible people in a crowd image and renders density heatmap.
        """
        # 1. Parse Image
        if isinstance(image_input, (str, Path)):
            img = Image.open(image_input).convert("RGB")
        elif isinstance(image_input, bytes):
            img = Image.open(io.BytesIO(image_input)).convert("RGB")
        elif isinstance(image_input, Image.Image):
            img = image_input.convert("RGB")
        else:
            raise TypeError(f"Unsupported image input type: {type(image_input)}")

        orig_w, orig_h = img.size

        # 2. Preprocess & Resize for Dilated Convolution Grid
        img_resized = img.resize(target_size, Image.Resampling.BILINEAR)
        img_tensor = self.transform(img_resized).unsqueeze(0).to(self.device)

        # 3. Model Inference
        with torch.no_grad():
            density_out = self.model(img_tensor)
            # Sum of 2D density map gives estimated count
            raw_count = float(torch.sum(density_out).item())

        estimated_count = max(0, round(raw_count))
        density_np = density_out.squeeze().cpu().numpy()

        # 4. Generate Density Heatmap Visualization (Base64)
        heatmap_base64 = None
        if generate_heatmap:
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.imshow(density_np, cmap="jet")
            ax.axis("off")
            plt.tight_layout(pad=0)

            buf = io.BytesIO()
            plt.savefig(buf, format="png", bbox_inches="tight", pad_inches=0, dpi=150)
            plt.close(fig)
            buf.seek(0)
            heatmap_base64 = "data:image/png;base64," + base64.b64encode(buf.read()).decode("utf-8")

        return {
            "estimated_people_count": estimated_count,
            "density_heatmap_base64": heatmap_base64,
            "original_dimensions": {"width": orig_w, "height": orig_h},
            "input_resolution": list(target_size),
            "model_architecture": "CSRNet-DilatedCNN",
            "model_version": "1.0.0-eccv18-qnrf",
            "disclaimer": "Estimate reflects visible people within uploaded image frame. Not physical indoor venue occupancy or calibrated people/m²."
        }
