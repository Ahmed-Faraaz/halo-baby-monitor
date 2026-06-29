from pathlib import Path
import argparse
import random

import pandas as pd
from sklearn.model_selection import train_test_split


AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}


def find_audio_files(data_root: Path) -> list[tuple[str, str]]:
    """
    Scan a dataset root organized as:

        data_root/
            class_a/
                file1.wav
                ...
            class_b/
                file2.wav
                ...

    Returns:
        A list of (filepath, label) pairs.
    """
    items: list[tuple[str, str]] = []

    if not data_root.exists():
        raise FileNotFoundError(f"Data root not found: {data_root}")

    class_dirs = [p for p in sorted(data_root.iterdir()) if p.is_dir()]
    if not class_dirs:
        raise ValueError(f"No class folders found under: {data_root}")

    for class_dir in class_dirs:
        label = class_dir.name
        for file_path in class_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in AUDIO_EXTENSIONS:
                items.append((file_path.as_posix(), label))

    if not items:
        raise ValueError(f"No audio files found under: {data_root}")

    return items


def make_split_dataframes(
    items: list[tuple[str, str]],
    seed: int,
    val_size: float,
    test_size: float,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Create stratified train/val/test splits.

    Args:
        items: List of (filepath, label)
        seed: Random seed
        val_size: Fraction of full dataset to use for validation
        test_size: Fraction of full dataset to use for test

    Returns:
        train_df, val_df, test_df
    """
    df = pd.DataFrame(items, columns=["filepath", "label"])

    if df["label"].nunique() < 2:
        raise ValueError("Need at least 2 classes to make stratified splits.")

    train_df, temp_df = train_test_split(
        df,
        test_size=(val_size + test_size),
        random_state=seed,
        stratify=df["label"],
    )

    val_fraction_of_temp = val_size / (val_size + test_size)

    val_df, test_df = train_test_split(
        temp_df,
        test_size=(1.0 - val_fraction_of_temp),
        random_state=seed,
        stratify=temp_df["label"],
    )

    return (
        train_df.reset_index(drop=True),
        val_df.reset_index(drop=True),
        test_df.reset_index(drop=True),
    )


def save_splits(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """
    Save split CSV files to disk.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    train_df.to_csv(output_dir / "train.csv", index=False)
    val_df.to_csv(output_dir / "val.csv", index=False)
    test_df.to_csv(output_dir / "test.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate train/val/test CSV manifests.")
    parser.add_argument(
        "--data-root",
        type=str,
        required=True,
        help="Path to raw dataset root with class subfolders.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        required=True,
        help="Directory where train.csv, val.csv, and test.csv will be saved.",
    )
    parser.add_argument(
        "--val-size",
        type=float,
        default=0.15,
        help="Validation fraction of full dataset.",
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.15,
        help="Test fraction of full dataset.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed.",
    )

    args = parser.parse_args()

    data_root = Path(args.data_root)
    output_dir = Path(args.output_dir)

    if args.val_size <= 0 or args.test_size <= 0:
        raise ValueError("val-size and test-size must be greater than 0.")

    if (args.val_size + args.test_size) >= 1.0:
        raise ValueError("val-size + test-size must be less than 1.0.")

    items = find_audio_files(data_root)

    train_df, val_df, test_df = make_split_dataframes(
        items=items,
        seed=args.seed,
        val_size=args.val_size,
        test_size=args.test_size,
    )

    save_splits(train_df, val_df, test_df, output_dir)

    print("\nSplit generation complete.")
    print(f"Data root:   {data_root}")
    print(f"Output dir:  {output_dir}")
    print(f"Train: {len(train_df)}")
    print(f"Val:   {len(val_df)}")
    print(f"Test:  {len(test_df)}")

    print("\nClass counts:")
    for split_name, split_df in [
        ("train", train_df),
        ("val", val_df),
        ("test", test_df),
    ]:
        counts = split_df["label"].value_counts().to_dict()
        print(f"  {split_name}: {counts}")


if __name__ == "__main__":
    main()