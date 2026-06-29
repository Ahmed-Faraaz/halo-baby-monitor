import torch
from src.halo.models import GateCNN

model = GateCNN()
x = torch.randn(8, 1, 48, 32)
y = model(x)

print("Input shape :", x.shape)
print("Output shape:", y.shape)