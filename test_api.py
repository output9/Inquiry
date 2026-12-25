import requests
import time

BASE = "http://127.0.0.1:8000"

resp = requests.post(f"{BASE}/research/start", json={"topic": "intermittent fasting longevity research"})
job_id = resp.json()["job_id"]
print(f"Job started: {job_id}")

print("\n--- Polling for status (checking every 3s) ---")
while True:
    r = requests.get(f"{BASE}/research/{job_id}/result")
    data = r.json()
    if "status" in data and data["status"] not in ("complete",):
        print(f"Status: {data}")
        time.sleep(3)
    else:
        break

print("\n--- FINAL RESULT ---")
print(data["paper"][:500], "...\n")
print("Evaluation scores:", data["evaluation"]["citation_accuracy_score"], data["evaluation"]["groundedness_score"])

print("\n--- NOTES ---")
notes = requests.get(f"{BASE}/research/{job_id}/notes").json()
print(notes["summary_points"][:500], "...")

print("\n--- CHAT TEST ---")
chat_resp = requests.post(f"{BASE}/research/{job_id}/chat", json={"message": "What's the main claim of this paper?"})
print(chat_resp.json()["answer"])