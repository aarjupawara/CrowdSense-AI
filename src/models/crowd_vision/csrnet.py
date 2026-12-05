"""
CrowdSense - Engine 2: CSRNet (Congested Scene Recognition Network) Architecture
Reference: Li, Zhang, Chen, "CSRNet: Dilated Convolutional Neural Networks for Understanding the Highly Congested Scenes", CVPR 2018.
"""


import torch
from torch import nn
from torchvision import models


class CSRNet(nn.Module):
    """
    CSRNet for crowd counting and density map estimation.
    Consists of a VGG-16 frontend (conv1 to conv4_3) followed by dilated convolutional backend.
    """

    def __init__(self, load_pretrained_vgg: bool = True):
        super().__init__()
        
        # 1. Frontend: First 10 convolutional layers of VGG-16 (with 3 max pools -> 1/8 resolution)
        vgg = models.vgg16(weights=models.VGG16_Weights.DEFAULT if load_pretrained_vgg else None)
        features = list(vgg.features.children())
        
        # Take layers up to conv4_3 (index 23 inclusive)
        self.frontend = nn.Sequential(*features[:23])

        # 2. Backend: 6 Dilated Convolutional layers (dilation rate = 2)
        # Keeps receptive field growing without reducing spatial resolution further
        self.backend = nn.Sequential(
            nn.Conv2d(512, 512, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.Conv2d(512, 512, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.Conv2d(512, 512, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.Conv2d(512, 256, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.Conv2d(256, 128, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 64, kernel_size=3, padding=2, dilation=2),
            nn.ReLU(inplace=True)
        )

        # 3. Output layer: 1x1 convolution mapping to continuous 2D density map
        self.output_layer = nn.Conv2d(64, 1, kernel_size=1)

        # Initialize backend weights with normal distribution if not pretrained
        self._init_backend_weights()

    def _init_backend_weights(self):
        for m in self.backend.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.normal_(m.weight, std=0.01)
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
        nn.init.normal_(self.output_layer.weight, std=0.01)
        if self.output_layer.bias is not None:
            nn.init.constant_(self.output_layer.bias, 0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.
        Args:
            x: Input image tensor of shape (B, 3, H, W).
        Returns:
            density_map: Output density map tensor of shape (B, 1, H/8, W/8).
        """
        x = self.frontend(x)
        x = self.backend(x)
        x = self.output_layer(x)
        return x
