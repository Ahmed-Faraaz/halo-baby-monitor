from pathlib import Path

import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np

from src.halo.audio.io import load_audio_mono
from src.halo.audio.windowing import select_window


def save_mel_spectrogram(
    audio_path: str,
    output_path: str,
    sample_rate: int = 16000,
    window_seconds: float = 4.0,
    n_mels: int = 64,
    frame_ms: float = 25.0,
    hop_ms: float = 10.0,
    window_mode: str = "best",
) -> None:
    waveform = load_audio_mono(audio_path, sample_rate=sample_rate)

    waveform = select_window(
        waveform=waveform,
        sample_rate=sample_rate,
        window_seconds=window_seconds,
        mode=window_mode,
    )

    frame_length = int((frame_ms / 1000.0) * sample_rate)
    hop_length = int((hop_ms / 1000.0) * sample_rate)

    mel = librosa.feature.melspectrogram(
        y=waveform,
        sr=sample_rate,
        n_fft=frame_length * 2,
        hop_length=hop_length,
        win_length=frame_length,
        n_mels=n_mels,
        power=2.0,
    )

    mel_db = librosa.power_to_db(mel, ref=np.max)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 4))
    librosa.display.specshow(
        mel_db,
        sr=sample_rate,
        hop_length=hop_length,
        x_axis="time",
        y_axis="mel",
    )
    plt.colorbar(format="%+2.0f dB")
    plt.title("Mel Spectrogram")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved mel spectrogram to: {output_path}")


if __name__ == "__main__":
    audio_file = "data/classifier/raw/discomfort" + "b0e160e-0505-459e-8ecb-304d7afae9d2-1437486974312-1.7-m-04-dc.wav""data\classifier\raw/discomfort/7b0e160e-0505-459e-8ecb-304d7afae9d2-1437486974312-1.7-m-04-dc.wav"
    output_file = "artifacts/figures/mel_spectrogram_dis.png"

    save_mel_spectrogram(
        audio_path=audio_file,
        output_path=output_file,
        sample_rate=16000,
        window_seconds=4.0,
        n_mels=64,
        frame_ms=25.0,
        hop_ms=10.0,
        window_mode="best",
    )
    