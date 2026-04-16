"""
Test 3 pass 2: Add bag - Runway Gen-4

Takes the result from test.py (character already wearing jacket + glasses)
and adds the red bag from bag.jpg as a second pass.
Keeps the pass 1 result and logs usage separately.

Install: pip install requests
"""

import os
import time
import base64
import json
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("RUNWAYML_API_SECRET")
BASE_URL = "https://api.dev.runwayml.com/v1"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "X-Runway-Version": "2024-11-06",
}

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

PROMPT = (
    "The @character carrying the red bag from @bag. "
    "Photorealistic, natural lighting, full body, same face and body as @character."
)


def encode(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def poll_task(task_id):
    url = f"{BASE_URL}/tasks/{task_id}"
    while True:
        time.sleep(3)
        result = requests.get(url, headers=HEADERS).json()
        status = result.get("status")
        print(f"  Status: {status}")
        if status == "SUCCEEDED":
            return result["output"][0]
        elif status in ("FAILED", "CANCELLED"):
            raise RuntimeError(f"Task failed: {result}")


def main():
    if not (OUTPUT_DIR / "result.png").exists():
        raise FileNotFoundError("Run test.py first to generate output/result.png")

    print("Generating pass 2: adding bag...")
    start = time.time()

    response = requests.post(
        f"{BASE_URL}/text_to_image",
        headers=HEADERS,
        json={
            "model": "gen4_image",
            "promptText": PROMPT,
            "ratio": "1024:1024",
            "referenceImages": [
                {"uri": f"data:image/png;base64,{encode('output/result.png')}", "tag": "character"},
                {"uri": f"data:image/jpeg;base64,{encode('bag.jpg')}", "tag": "bag"},
            ],
        },
    ).json()

    task_id = response.get("id")
    if not task_id:
        raise RuntimeError(f"No task ID: {response}")

    image_url = poll_task(task_id)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / "result_with_bag.png"
    out_path.write_bytes(image_data)
    print(f"Saved: {out_path}")

    log_entry = {
        "pass": 2,
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"Time: {elapsed}s")


if __name__ == "__main__":
    main()
