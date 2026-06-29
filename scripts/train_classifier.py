import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import torch
from sklearn.metrics import classification_report, confusion_matrix

from src.halo.data.dataset import get_dataloaders
from src.halo.models import CryReasonClassifier, ClassifierModelConfig
from src.halo.training import train_model
from src.halo.utils.config import load_yaml_config
from src.halo.utils.logging import get_logger
from src.halo.utils.seed import set_seed


def parse_args():
    parser = argparse.ArgumentParser(description="Train HALO classifier model")
    parser.add_argument("--config", default="configs/classifier.yaml")
    parser.add_argument("--eval-only", action="store_true")
    parser.add_argument("--checkpoint", default=None)
    return parser.parse_args()


def get_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def load_checkpoint(path: str, model: torch.nn.Module, device: torch.device) -> dict:
    ckpt = torch.load(path, map_location=device)
    model.load_state_dict(ckpt["model_state_dict"])
    return ckpt


@torch.no_grad()
def evaluate_model(model, loader, cfg, device, split="test"):
    model.eval()

    class_names = cfg["model"]["class_names"]
    report_dir = Path(cfg["paths"]["report_dir"])
    report_dir.mkdir(parents=True, exist_ok=True)

    all_preds = []
    all_labels = []

    for x, y in loader:
        x = x.to(device, non_blocking=True)
        logits = model(x)
        preds = logits.argmax(dim=1).cpu().tolist()

        all_preds.extend(preds)
        all_labels.extend(y.tolist())

    acc = 100.0 * sum(p == l for p, l in zip(all_preds, all_labels)) / max(1, len(all_labels))

    report = classification_report(
        all_labels,
        all_preds,
        target_names=class_names,
        digits=4,
        zero_division=0,
    )

    print(f"\n{split.upper()} Accuracy: {acc:.2f}%\n")
    print(report)

    (report_dir / f"{split}_report.txt").write_text(
        f"Accuracy: {acc:.2f}%\n\n{report}",
        encoding="utf-8",
    )

    cm = confusion_matrix(all_labels, all_preds, labels=list(range(len(class_names))))
    cm = cm.astype(float)

    row_sums = cm.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1.0
    cm_norm = cm / row_sums

    plt.figure(figsize=(7, 6))
    plt.imshow(cm_norm, interpolation="nearest", aspect="auto")
    plt.title(f"{split.capitalize()} Confusion Matrix")
    plt.colorbar()
    plt.xticks(range(len(class_names)), class_names, rotation=45, ha="right")
    plt.yticks(range(len(class_names)), class_names)

    for i in range(cm_norm.shape[0]):
        for j in range(cm_norm.shape[1]):
            plt.text(j, i, f"{cm_norm[i, j]:.2f}", ha="center", va="center")

    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.tight_layout()
    plt.savefig(report_dir / f"{split}_confusion_matrix.png", dpi=150)
    plt.close()

    return {"accuracy": acc, "report": report}


def main():
    args = parse_args()
    cfg = load_yaml_config(args.config)
    device = get_device()

    set_seed(cfg["train"]["seed"])

    logger = get_logger("train_classifier")
    logger.info(f"{cfg['project_name']} | classifier | device={device}")

    for key in ("checkpoint_dir", "export_dir", "report_dir"):
        Path(cfg["paths"][key]).mkdir(parents=True, exist_ok=True)

    loaders = get_dataloaders(cfg)

    model_cfg = ClassifierModelConfig(
        in_channels=cfg["model"].get("in_channels", 1),
        num_classes=cfg["model"]["num_classes"],
        base_channels=cfg["model"].get("base_channels", 32),
        dropout=cfg["model"].get("dropout", 0.3),
    )
    model = CryReasonClassifier(model_cfg).to(device)

    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    logger.info(f"Trainable params: {params:,}")

    best_ckpt = Path(cfg["paths"]["checkpoint_dir"]) / "best_model.pth"

    if args.eval_only:
        ckpt_path = args.checkpoint or str(best_ckpt)
        logger.info(f"Loading checkpoint: {ckpt_path}")
        load_checkpoint(ckpt_path, model, device=device)
        metrics = evaluate_model(model, loaders["test"], cfg, device, split="test")
        logger.info(f"Test accuracy: {metrics['accuracy']:.2f}%")
        return

    class_weights = loaders["train"].dataset.class_weights()
    logger.info(f"Class weights: {class_weights.tolist()}")

    train_model(
        model=model,
        loaders=loaders,
        cfg=cfg,
        device=device,
        class_weights= None,
    )

    logger.info("Evaluating best checkpoint on test set...")
    load_checkpoint(str(best_ckpt), model, device=device)
    metrics = evaluate_model(model, loaders["test"], cfg, device, split="test")
    logger.info(f"Test accuracy: {metrics['accuracy']:.2f}%")
    logger.info("Done.")


if __name__ == "__main__":
    main()