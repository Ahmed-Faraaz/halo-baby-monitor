from pathlib import Path
import librosa
import numpy as np

"""
    Load an audio file as a mono waveform at a fixed sample rate.

    Why this exists:
    - Keeps all audio loading behavior in one place
    - Ensures both models receive audio in the same format
    - Matches the previous HALO behavior of 16 kHz mono audio

    Args:
        path: Path to the audio file.
        sample_rate: Target sampling rate.

    Returns:
        A 1D NumPy array containing the mono waveform.
"""

def load_audio_mono(path: str | Path, sample_rate: int = 16000) -> np.ndarray:
    
    path = Path(path)
    
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")
    
    waveform, _ = librosa.load(path, sr=sample_rate, mono=True)
    return waveform.astype(np.float32)