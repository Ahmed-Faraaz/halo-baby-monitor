from pathlib import Path
from typing import Any

import torch

from src.halo.audio.io import load_audio_mono
from src.halo.audio.features import waveform_to_tensor
from src.halo.models import (
    GateCNN,
    GateModelConfig,
    CryReasonClassifier,
    ClassifierModelConfig,
)
from src.halo.utils.config import load_yaml_config


class TwoStagePredictor:
    """
    Two-stage PyTorch inference wrapper.

    Stage 1:
        gate model -> cry vs not_cry

    Stage 2:
        classifier model -> cry reason
        only runs if stage 1 predicts cry above threshold

    Public API:
        predict_file(path) -> dict

    Returned dict is designed to stay compatible with the existing backend/UI:
        {
            "pred_label": "...",
            "scores": {...},
            "stage1": {...},
            "triggered_stage2": bool,
        }
    """

    def __init__(
        self,
        gate_config_path: str = "configs/gate.yaml",
        classifier_config_path: str = "configs/classifier.yaml",
        gate_checkpoint_path: str = "artifacts/gate/checkpoints/best_model.pth",
        classifier_checkpoint_path: str = "artifacts/classifier/checkpoints/best_model.pth",
        gate_threshold: float = 0.5,
        device: str | None = None,
    ) -> None:
        self.device = self._get_device(device)
        self.gate_threshold = gate_threshold

        # Load configs
        self.gate_cfg = load_yaml_config(gate_config_path)
        self.cls_cfg = load_yaml_config(classifier_config_path)

        # Build and load stage 1 gate
        gate_model_cfg = GateModelConfig(
            in_channels=self.gate_cfg["model"].get("in_channels", 1),
            num_classes=self.gate_cfg["model"]["num_classes"],
            base_channels=self.gate_cfg["model"].get("base_channels", 16),
            dropout=self.gate_cfg["model"].get("dropout", 0.2),
        )
        self.gate_model = GateCNN(gate_model_cfg).to(self.device)
        self._load_checkpoint(self.gate_model, gate_checkpoint_path)
        self.gate_model.eval()

        # Build and load stage 2 classifier
        cls_model_cfg = ClassifierModelConfig(
            in_channels=self.cls_cfg["model"].get("in_channels", 1),
            num_classes=self.cls_cfg["model"]["num_classes"],
            base_channels=self.cls_cfg["model"].get("base_channels", 32),
            dropout=self.cls_cfg["model"].get("dropout", 0.3),
        )
        self.cls_model = CryReasonClassifier(cls_model_cfg).to(self.device)
        self._load_checkpoint(self.cls_model, classifier_checkpoint_path)
        self.cls_model.eval()

    def _get_device(self, device: str | None) -> torch.device:
        if device is not None:
            return torch.device(device)
        if torch.cuda.is_available():
            return torch.device("cuda")
        if torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")

    def _load_checkpoint(self, model: torch.nn.Module, checkpoint_path: str) -> None:
        ckpt_path = Path(checkpoint_path)
        if not ckpt_path.exists():
            raise FileNotFoundError(f"Checkpoint not found: {ckpt_path}")

        ckpt = torch.load(ckpt_path, map_location=self.device, weights_only=False)
        model.load_state_dict(ckpt["model_state_dict"])

    def _prepare_tensor(self, audio_path: str | Path, cfg: dict[str, Any]) -> torch.Tensor:
        audio_cfg = cfg["audio"]

        waveform = load_audio_mono(
            path=audio_path,
            sample_rate=audio_cfg["sample_rate"],
        )

        x = waveform_to_tensor(
            waveform=waveform,
            sample_rate=audio_cfg["sample_rate"],
            window_seconds=audio_cfg["window_seconds"],
            n_mels=audio_cfg["n_mels"],
            frame_ms=audio_cfg["frame_ms"],
            hop_ms=audio_cfg["hop_ms"],
            target_frames=audio_cfg["target_frames"],
            window_mode=audio_cfg.get("window_mode", "best"),
        )

        # dataset returns (1, T, M) for one sample
        # model expects batch dimension too -> (1, 1, T, M)
        return x.unsqueeze(0).to(self.device)

    @torch.no_grad()
    def _predict_with_model(
        self,
        audio_path: str | Path,
        cfg: dict[str, Any],
        model: torch.nn.Module,
    ) -> dict[str, Any]:
        x = self._prepare_tensor(audio_path, cfg)
        logits = model(x)
        probs = torch.softmax(logits, dim=1)[0].cpu()

        class_names = cfg["model"]["class_names"]
        scores = {class_names[i]: float(probs[i]) for i in range(len(class_names))}
        pred_idx = int(torch.argmax(probs).item())
        pred_label = class_names[pred_idx]

        return {
            "pred_label": pred_label,
            "scores": scores,
        }

    def predict_file(self, audio_path: str | Path) -> dict[str, Any]:
        audio_path = str(audio_path)

        # Stage 1
        gate_result = self._predict_with_model(audio_path, self.gate_cfg, self.gate_model)
        cry_prob = gate_result["scores"].get("cry", 0.0)

        # If stage 1 says not cry, stop here and return gate result in compatible form
        if cry_prob < self.gate_threshold:
            not_cry_scores = gate_result["scores"]

            return {
                "pred_label": "not_cry",
                "scores": not_cry_scores,
                "stage1": gate_result,
                "triggered_stage2": False,
            }

        # Stage 2
        cls_result = self._predict_with_model(audio_path, self.cls_cfg, self.cls_model)

        return {
            "pred_label": cls_result["pred_label"],
            "scores": cls_result["scores"],
            "stage1": gate_result,
            "triggered_stage2": True,
        }