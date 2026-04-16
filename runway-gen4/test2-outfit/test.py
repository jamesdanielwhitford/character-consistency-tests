"""
Test 3: Outfit try-on - Runway Gen-4

Sends the character photo as @character plus jacket as @jacket and glasses
as @glasses. Runway Gen-4 supports up to 3 reference images total.
The bag is omitted due to the 3-image limit.
Single call -> one result showing the character wearing the items.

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
    "The @character wearing the patchwork knitted jacket from @jacket "
    "and the Oakley sunglasses from @glasses. "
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
    print("Generating outfit try-on...")
    start = time.time()

    response = requests.post(
        f"{BASE_URL}/text_to_image",
        headers=HEADERS,
        json={
            "model": "gen4_image",
            "promptText": PROMPT,
            "ratio": "1024:1024",
            "referenceImages": [
                {"uri": f"data:image/jpeg;base64,{encode('character.jpg')}", "tag": "character"},
                {"uri": f"data:image/jpeg;base64,{encode('jacket.jpg')}", "tag": "jacket"},
                {"uri": f"data:image/png;base64,{encode('glasses.png')}", "tag": "glasses"},
            ],
        },
    ).json()

    task_id = response.get("id")
    if not task_id:
        raise RuntimeError(f"No task ID: {response}")

    image_url = poll_task(task_id)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / "result.png"
    out_path.write_bytes(image_data)
    print(f"Saved: {out_path}")

    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"Time: {elapsed}s")


if __name__ == "__main__":
    main()
