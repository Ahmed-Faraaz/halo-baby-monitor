import numpy as np

"""
    Force a waveform to a fixed number of samples.

    If the waveform is too short, pad with zeros.
    If it is too long, trim it.

    Args:
        waveform: Input 1D waveform.
        target_length: Required number of samples.

    Returns:
        Waveform with exactly target_length samples.
"""

def pad_or_trim(waveform: np.ndarray, target_length: int) -> np.ndarray:

    current_length = len(waveform)

    if current_length == target_length:
        return waveform

    if current_length < target_length:
        pad_amount = target_length - current_length
        return np.pad(waveform, (0, pad_amount)).astype(np.float32)

    return waveform[:target_length].astype(np.float32)


"""
    Select a fixed-length analysis window from a waveform.

    Supported modes:
    - first: take the first window
    - last: take the last window
    - center: take the centered window
    - best: choose the loudest window by average energy

    The 'best' mode is useful when the meaningful sound is only present in part of the clip.

    Args:
        waveform: Input 1D waveform.
        sample_rate: Audio sample rate.
        window_seconds: Desired window duration.
        mode: Window selection strategy.
        step_seconds: Sliding step used for best-window search.

    Returns:
        A waveform segment with fixed length.
"""

def select_window(
    waveform: np.ndarray,
    sample_rate: int,
    window_seconds: float,
    mode: str = "best",
    step_seconds: float = 0.25,
) -> np.ndarray:

    target_length = int(sample_rate * window_seconds)

    if len(waveform) <= target_length:
        return pad_or_trim(waveform, target_length)

    if mode == "first":
        return waveform[:target_length].astype(np.float32)

    if mode == "last":
        return waveform[-target_length:].astype(np.float32)

    if mode == "center":
        center = len(waveform) // 2
        start = center - target_length // 2
        end = start + target_length
        return waveform[start:end].astype(np.float32)

    if mode != "best":
        raise ValueError(f"Unsupported window mode: {mode}")

    step_size = int(sample_rate * step_seconds)
    best_start = 0
    best_energy = -1.0

    for start in range(0, len(waveform) - target_length + 1, step_size):
        segment = waveform[start:start + target_length]
        energy = float(np.mean(segment * segment))

        if energy > best_energy:
            best_energy = energy
            best_start = start

    best_end = best_start + target_length
    return waveform[best_start:best_end].astype(np.float32)