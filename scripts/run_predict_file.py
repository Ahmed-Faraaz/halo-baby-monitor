#!/usr/bin/env python3
"""Post a single WAV file to the backend /predict_file endpoint.

Usage:
  python scripts/run_predict_file.py [FILE_PATH] [HOST]

Defaults:
  FILE_PATH: data/test/burping/232c.wav
  HOST: http://127.0.0.1:8000

Requires: requests (pip install requests)
"""
import sys
from pathlib import Path

try:
    import requests
except Exception:
    print("The 'requests' library is required. Install with: pip install requests")
    sys.exit(2)


def main():
    file_arg = sys.argv[1] if len(sys.argv) > 1 else "data/test/burping/232c.wav"
    host = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8000"

    p = Path(file_arg)
    if not p.exists():
        print(f"File not found: {p}")
        sys.exit(3)

    url = f"{host.rstrip('/')}/predict_file"
    print(f"Posting {p} -> {url}")

    # quick reachability check
    try:
        rhead = requests.get(host, timeout=3)
        print(f"Server reachable, root status: {rhead.status_code}")
    except Exception as e:
        print(f"Warning: can't reach {host} — {e}")
        print("Make sure the server is running (uvicorn src.backend:app --reload --port 8000)")
        # continue anyway to show clearer failure messages

    with p.open("rb") as f:
        files = {"file": (p.name, f, "audio/wav")}
        try:
            r = requests.post(url, files=files, timeout=60)
        except Exception as e:
            print(f"Request failed: {e}")
            sys.exit(4)

    print("Status:", r.status_code)
    ct = r.headers.get('Content-Type', '')
    if 'application/json' in ct:
        try:
            print(r.json())
        except Exception:
            print(r.text)
    else:
        print(r.text)


if __name__ == '__main__':
    main()
