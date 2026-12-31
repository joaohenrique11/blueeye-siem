import socket
import sys
import time

import requests

API_URL = "http://localhost:8000/ingest"
HOST = socket.gethostname()

def follow(path):
    with open(path, "r") as f:
        f.seek(0, 2)
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            yield line.rstrip("\n")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "fake_auth.log"
    print(f"Watching {path}...")
    try:
        for line in follow(path):
            if not line.strip():
                continue
            try:
                response = requests.post(
                    API_URL, json={"host": HOST, "message": line}, timeout=5
                )
                print(response.json(), "<-", line[:60])
            except requests.RequestException as e:
                print(f"Failed to send: {e}")
    except KeyboardInterrupt:
        print("\nCollector stopped.")
            