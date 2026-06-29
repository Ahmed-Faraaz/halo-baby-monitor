import librosa
import numpy as np
import torch

from .windowing import select_window


def resize_time_axis(log_mel: np.ndarray, target_frames: int) -> np.ndarray:
    """
    Resize a log-Mel spectrogram along the time axis using interpolation.

    Input shape:
        (time_frames, n_mels)

    Output shape:
        (target_frames, n_mels)
    """
    current_frames, n_mels = log_mel.shape

    if current_frames == target_frames:
        return log_mel.astype(np.float32)

    original_positions = np.arange(current_frames, dtype=np.float32)
    target_positions = np.linspace(0, current_frames - 1, target_frames, dtype=np.float32)

    resized = np.empty((target_frames, n_mels), dtype=np.float32)

    for mel_idx in range(n_mels):
        resized[:, mel_idx] = np.interp(
            target_positions,
            original_positions,
            log_mel[:, mel_idx],
        )

    return resized.astype(np.float32)


def waveform_to_logmel(
    waveform: np.ndarray,
    sample_rate: int = 16000,
    window_seconds: float = 1.5,
    n_mels: int = 32,
    frame_ms: float = 25.0,
    hop_ms: float = 10.0,
    target_frames: int = 48,
    window_mode: str = "best",
) -> np.ndarray:
    """
    Convert a waveform into a normalized log-Mel feature array.

    Output shape:
        (target_frames, n_mels)
    """
    clipped_waveform = select_window(
        waveform=waveform,
        sample_rate=sample_rate,
        window_seconds=window_seconds,
        mode=window_mode,
    )

    frame_length = int((frame_ms / 1000.0) * sample_rate)
    hop_length = int((hop_ms / 1000.0) * sample_rate)

    mel = librosa.feature.melspectrogram(
        y=clipped_waveform,
        sr=sample_rate,
        n_fft=frame_length * 2,
        hop_length=hop_length,
        win_length=frame_length,
        n_mels=n_mels,
        power=2.0,
    )

    log_mel = librosa.power_to_db(mel, ref=np.max).T
    log_mel = np.clip(log_mel, -80.0, 0.0)

    log_mel = resize_time_axis(log_mel, target_frames=target_frames)

    log_mel_01 = (log_mel + 80.0) / 80.0
    return log_mel_01.astype(np.float32)


def waveform_to_tensor(
    waveform: np.ndarray,
    sample_rate: int = 16000,
    window_seconds: float = 1.5,
    n_mels: int = 32,
    frame_ms: float = 25.0,
    hop_ms: float = 10.0,
    target_frames: int = 48,
    window_mode: str = "best",
) -> torch.Tensor:
    """
    Convert a waveform into a PyTorch tensor for model input.

    Returned tensor shape:
        (1, target_frames, n_mels)
    """
    features = waveform_to_logmel(
        waveform=waveform,
        sample_rate=sample_rate,
        window_seconds=window_seconds,
        n_mels=n_mels,
        frame_ms=frame_ms,
        hop_ms=hop_ms,
        target_frames=target_frames,
        window_mode=window_mode,
    )

    tensor = torch.from_numpy(features).unsqueeze(0)
    return tensor.float()