from dataclasses import dataclass

import torch
import torch.nn as nn


@dataclass
class ClassifierModelConfig:
    """
    Config for the stage-2 cry reason classifier.

    Expected input shape:
        (batch_size, 1, time_frames, n_mels)

    Example:
        (32, 1, 96, 64)

    Output:
        Raw logits for the 5 cry-reason classes.
    """
    in_channels: int = 1
    num_classes: int = 5
    base_channels: int = 32
    dropout: float = 0.30


class ConvBNReLU(nn.Module):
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
                in_channels,
                out_channels,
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


class ResidualBlock(nn.Module):
    def __init__(self, channels: int) -> None:
        super().__init__()

        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(channels)
        self.relu = nn.ReLU(inplace=True)

        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        identity = x

        out = self.conv1(x)
        out = self.bn1(out)
        out = self.relu(out)

        out = self.conv2(out)
        out = self.bn2(out)

        out = out + identity
        out = self.relu(out)

        return out


class DownsampleBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int) -> None:
        super().__init__()

        self.block = nn.Sequential(
            nn.Conv2d(
                in_channels,
                out_channels,
                kernel_size=3,
                stride=2,
                padding=1,
                bias=False,
            ),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.block(x)


class CryReasonClassifier(nn.Module):
    """
    Stage-2 classifier for cry reason prediction.
    """

    def __init__(self, config: ClassifierModelConfig | None = None) -> None:
        super().__init__()

        self.config = config or ClassifierModelConfig()
        c = self.config.base_channels

        self.stem = ConvBNReLU(
            in_channels=self.config.in_channels,
            out_channels=c,
            kernel_size=3,
            stride=1,
            padding=1,
        )

        self.stage1 = nn.Sequential(
            ResidualBlock(c),
            ResidualBlock(c),
        )

        self.down1 = DownsampleBlock(c, c * 2)
        self.stage2 = nn.Sequential(
            ResidualBlock(c * 2),
            ResidualBlock(c * 2),
        )

        self.down2 = DownsampleBlock(c * 2, c * 4)
        self.stage3 = nn.Sequential(
            ResidualBlock(c * 4),
            ResidualBlock(c * 4),
        )

        self.down3 = DownsampleBlock(c * 4, c * 8)
        self.stage4 = nn.Sequential(
            ResidualBlock(c * 8),
            ResidualBlock(c * 8),
        )

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(c * 8, c * 4),
            nn.ReLU(inplace=True),
            nn.Dropout(self.config.dropout),
            nn.Linear(c * 4, self.config.num_classes),
        )

        self._init_weights()

    def _init_weights(self) -> None:
        for module in self.modules():
            if isinstance(module, nn.Conv2d):
                nn.init.kaiming_normal_(module.weight, nonlinearity="relu")
            elif isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)

        x = self.stage1(x)

        x = self.down1(x)
        x = self.stage2(x)

        x = self.down2(x)
        x = self.stage3(x)

        x = self.down3(x)
        x = self.stage4(x)

        x = self.pool(x)
        x = self.classifier(x)

        return x