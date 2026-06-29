import torch
from src.halo.models import CryReasonClassifier

model = CryReasonClassifier()
x = torch.randn(8, 1, 96, 64)
y = model(x)

print("Input shape :", x.shape)
print("Output shape:", y.shape)