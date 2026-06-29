from dataclasses import dataclass

import torch
import torch.nn as nn


@dataclass
class GateModelConfig:
    """
    Config for the stage-1 gate model.

    Input shape:
        (batch_size, 1, time_frames, n_mels)

    Example:
        (32, 1, 48, 32)

    Output:
        Raw logits for:
        ['not_cry', 'cry']
    """
    in_channels: int = 1
    num_classes: int = 2
    base_channels: int = 16
    dropout: float = 0.20


class ConvBlock(nn.Module):
    """
    Simple reusable conv block:
        Conv2d -> BatchNorm2d -> ReLU
    """

    def __init__(
        self,
        in_channels: int,
        out_channels: int,
        kernel_size: int | tuple[int, int] = 3,
        stride: int | tuple[int, int] = 1,
        padding: int | tuple[int, int] = 1,
    ) -> None:
        super().__init__()

        self.block = nn.Sequential(
            nn.Conv2d(
                in_channels=in_channels,
                out_channels=out_channels,
                kernel_size=kernel_size,
                stride=stride,
                padding=padding,
                bias=False,
            ),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.block(x)


class GateCNN(nn.Module):
    """
    Lightweight CNN for cry vs not_cry detection.

    Design goals:
    - small
    - fast
    - easy to understand
    - suitable for stage-1 triggering
    """

    def __init__(self, config: GateModelConfig | None = None) -> None:
        super().__init__()

        self.config = config or GateModelConfig()
        c = self.config.base_channels

        self.features = nn.Sequential(
            ConvBlock(self.config.in_channels, c),
            nn.MaxPool2d(kernel_size=2, stride=2),

            ConvBlock(c, c * 2),
            nn.MaxPool2d(kernel_size=2, stride=2),

            ConvBlock(c * 2, c * 4),
            nn.MaxPool2d(kernel_size=2, stride=2),

            ConvBlock(c * 4, c * 4),
        )

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(self.config.dropout),
            nn.Linear(c * 4, self.config.num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Tensor of shape (B, 1, T, M)

        Returns:
            Logits of shape (B, num_classes)
        """
        x = self.features(x)
        x = self.pool(x)
        x = self.classifier(x)
        return x