#!/usr/bin/env python3
"""Send vitals/battery every 1 second, and optionally trigger audio uploads manually.

Usage:
    python scripts/send_vitals_stream.py [HOST] [HEART_RATE] [TEMPERATURE]

Defaults:
    HOST=http://127.0.0.1:8000
    HEART_RATE=125
    TEMPERATURE=36.8

Controls while running:
    Press Enter  -> play and upload a random allowed WAV
    Type q + Enter -> quit
"""

import sys
import time
import random
import threading
import queue
from pathlib import Path
import requests

try:
    import winsound
except Exception:
    winsound = None


def now_ms() -> int:
    return int(time.time() * 1000)


def play_wav(path: Path) -> None:
    if winsound is None:
        print(f"winsound not available, skipping playback: {path}")
        return
    try:
        print(f"Playing: {path}")
        winsound.PlaySound(str(path), winsound.SND_FILENAME)
    except Exception as e:
        print(f"Playback error: {e}")


def find_allowed_wavs() -> list[Path]:
    allowed_roots = [
        Path("data/classifier/raw"),
        Path("data/gate/raw/not_cry"),
    ]

    wavs = []
    for root in allowed_roots:
        if root.exists():
            wavs.extend([p for p in root.rglob("*.wav") if p.is_file()])

    return wavs


def upload_wav(host: str, path: Path) -> None:
    url = host.rstrip("/") + "/predict_file"

    try:
        with path.open("rb") as fh:
            files = {"file": (path.name, fh, "audio/wav")}
            response = requests.post(url, files=files, timeout=30)

        print(f"Audio upload -> {response.status_code}")

        try:
            payload = response.json()
            print(payload)
        except Exception:
            print(response.text[:500])

    except Exception as e:
        print(f"Audio upload error: {e}")


def input_listener(cmd_queue: queue.Queue) -> None:
    while True:
        try:
            user_input = input().strip().lower()
            cmd_queue.put(user_input)
        except EOFError:
            cmd_queue.put("q")
            return
        except Exception:
            cmd_queue.put("q")
            return


def main() -> None:
    host = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    base_hr = int(sys.argv[2]) if len(sys.argv) > 2 else 125
    base_temp = float(sys.argv[3]) if len(sys.argv) > 3 else 36.8

    vitals_url = host.rstrip("/") + "/vitals"
    battery_url = host.rstrip("/") + "/battery"

    print(f"Posting vitals and battery to {host} every 1s.")
    print("Press Enter to play + upload a random allowed WAV.")
    print("Type q and press Enter to quit.")

    cmd_queue: queue.Queue[str] = queue.Queue()
    listener = threading.Thread(target=input_listener, args=(cmd_queue,), daemon=True)
    listener.start()

    battery_level = 100.0
    hr_pattern = [0, 1, -1, 2, -2, 1, 0, -1]
    temp_pattern = [0.00, 0.02, 0.01, -0.01, 0.00, 0.01, -0.02, 0.00]

    i = 0
    try:
        while True:
            ts = now_ms()

            heart_rate = base_hr + hr_pattern[i % len(hr_pattern)]
            temperature = round(base_temp + temp_pattern[i % len(temp_pattern)], 2)

            vitals_payload = {
                "heart_rate": heart_rate,
                "temperature": temperature,
                "timestamp": ts,
            }

            is_charging = (i % 180) < 10

            if is_charging:
                battery_level = min(100.0, battery_level + 0.10)
            else:
                battery_level = max(0.0, battery_level - 0.01)

            battery_payload = {
                "battery_level": round(battery_level, 1),
                "is_charging": is_charging,
                "timestamp": ts,
            }

            try:
                headers = {"Connection": "close"}

                rv = requests.post(vitals_url, json=vitals_payload, headers=headers, timeout=5)
                print(
                    f"[{time.strftime('%H:%M:%S')}] "
                    f"vitals -> {rv.status_code} | "
                    f"hr={heart_rate} bpm temp={temperature} °C"
                )

                rb = requests.post(battery_url, json=battery_payload, headers=headers, timeout=5)
                print(
                    f"[{time.strftime('%H:%M:%S')}] "
                    f"battery -> {rb.status_code} | "
                    f"level={battery_payload['battery_level']}% "
                    f"charging={battery_payload['is_charging']}"
                )

            except Exception as e:
                print(f"Request error: {e}")

            while not cmd_queue.empty():
                cmd = cmd_queue.get_nowait()

                if cmd == "q":
                    print("Stopping by user request.")
                    return

                if cmd == "":
                    wavs = find_allowed_wavs()
                    if not wavs:
                        print("No allowed WAV files found under data/classifier/raw or data/gate/raw/not_cry")
                    else:
                        choice = random.choice(wavs)
                        print(f"Selected audio: {choice}")
                        play_wav(choice)
                        upload_wav(host, choice)

            i += 1
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopped by user")


if __name__ == "__main__":
    main()