import requests
import json

BASE = "http://127.0.0.1:8000"

resp = requests.post(f"{BASE}/research/start", json={"topic": "intermittent fasting longevity research"})
job_id = resp.json()["job_id"]
print(f"Job started: {job_id}\n")

print("--- Streaming progress ---")
with requests.get(f"{BASE}/research/{job_id}/stream", stream=True) as r:
    for line in r.iter_lines():
        if line:
            decoded = line.decode("utf-8")
            if decoded.startswith("data: "):
                event = json.loads(decoded[6:])
                print(event)
                if event.get("status") in ("complete", "error"):
                    break