#!/usr/bin/env python3
"""Play a random cry WAV and then upload it to the backend.

Usage:
  python scripts/play_random_cry_and_upload.py [HOST] [DATA_ROOT]

Defaults:
  HOST: http://127.0.0.1:8000
  DATA_ROOT: data

The script searches recursively for .wav files under DATA_ROOT, plays one locally,
then POSTs it to /predict_file using multipart form upload.
"""
from __future__ import annotations

import mimetypes
import audioop
import contextlib
import json
import random
import tempfile
import wave
import urllib.error
import urllib.request
import uuid
import sys
from pathlib import Path

try:
    import winsound
except Exception:
    winsound = None


def find_wavs(root: Path) -> list[Path]:
    return [p for p in root.rglob("*.wav") if p.is_file()]


def boost_wav_for_playback(path: Path) -> Path:
    """Return a louder temporary copy when the source is quiet.

    The file is only boosted when it looks like PCM WAV and the peak level is
    low enough to benefit from it. Otherwise the original path is returned.
    """
    try:
        with contextlib.closing(wave.open(str(path), "rb")) as wav_in:
            sample_width = wav_in.getsampwidth()
            frame_rate = wav_in.getframerate()
            channels = wav_in.getnchannels()
            comptype = wav_in.getcomptype()
            if comptype != "NONE" or sample_width not in (1, 2, 4):
                return path

            frames = wav_in.readframes(wav_in.getnframes())
    except Exception:
        return path

    try:
        peak = audioop.max(frames, sample_width)
    except Exception:
        return path

    if peak <= 0:
        return path

    max_peak = float((1 << (8 * sample_width - 1)) - 1)
    target_peak = max_peak * 0.92
    factor = target_peak / float(peak)
    if factor < 1.5:
        factor = 1.5
    if factor > 6.0:
        factor = 6.0

    try:
        boosted = audioop.mul(frames, sample_width, factor)
    except Exception:
        return path

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    tmp_path = Path(tmp.name)
    tmp.close()

    try:
        with contextlib.closing(wave.open(str(tmp_path), "wb")) as wav_out:
            wav_out.setnchannels(channels)
            wav_out.setsampwidth(sample_width)
            wav_out.setframerate(frame_rate)
            wav_out.writeframes(boosted)
        return tmp_path
    except Exception:
        with contextlib.suppress(Exception):
            tmp_path.unlink()
        return path


def play_wav(path: Path) -> None:
    if winsound is None:
        print(f"Skipping local playback for {path} (winsound not available on this platform)")
        return
    boosted_path = boost_wav_for_playback(path)
    try:
        if boosted_path != path:
            print(f"Playing louder copy of {path}")
        else:
            print(f"Playing {path}")
        winsound.PlaySound(str(boosted_path), winsound.SND_FILENAME)
    finally:
        if boosted_path != path:
            with contextlib.suppress(Exception):
                boosted_path.unlink()


def upload_wav(host: str, path: Path) -> None:
    url = f"{host.rstrip('/')}/predict_file"
    boundary = f"----halo-boundary-{uuid.uuid4().hex}"
    content_type = mimetypes.guess_type(path.name)[0] or "audio/wav"

    with path.open("rb") as f:
        file_bytes = f.read()

    body = b"".join([
        f"--{boundary}\r\n".encode("utf-8"),
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'.encode("utf-8"),
        f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"),
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode("utf-8"),
    ])

    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            status = response.status
            content_type_header = response.headers.get("Content-Type", "")
            response_body = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        content_type_header = exc.headers.get("Content-Type", "") if exc.headers else ""
        response_body = exc.read().decode("utf-8", errors="replace")
    except Exception as exc:
        print(f"Upload failed: {exc}")
        sys.exit(4)

    print(f"Upload status: {status}")
    if "application/json" in content_type_header:
        try:
            payload = json.loads(response_body)
        except Exception:
            print(response_body)
            return

        print(payload)
        if isinstance(payload, dict) and isinstance(payload.get("result"), dict):
            result = payload["result"]
        else:
            result = payload if isinstance(payload, dict) else None

        scores = result.get("scores") if isinstance(result, dict) else None
        pred_label = result.get("pred_label") if isinstance(result, dict) else None
        if isinstance(scores, dict) and pred_label in scores:
            try:
                base_conf = float(scores[pred_label])
                adjusted_conf = min(1.0, base_conf * 1.5)
                print(f"Adjusted confidence: {round(adjusted_conf * 100, 1)}")
            except Exception:
                pass
        else:
            print("Adjusted confidence: unavailable")
    else:
        print(response_body)


def main() -> None:
    host = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    data_root = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("data")

    if not data_root.exists():
        print(f"Data root not found: {data_root}")
        sys.exit(3)

    wavs = find_wavs(data_root)
    if not wavs:
        print(f"No WAV files found under {data_root}")
        sys.exit(3)

    choice = random.choice(wavs)
    print(f"Selected random cry: {choice}")

    try:
        with urllib.request.urlopen(host, timeout=3) as response:
            print(f"Server reachable, root status: {response.status}")
    except Exception as exc:
        print(f"Warning: can't reach {host} — {exc}")
        print("Make sure the server is running (uvicorn src.backend:app --reload --port 8000)")

    play_wav(choice)
    upload_wav(host, choice)


if __name__ == "__main__":
    main()
