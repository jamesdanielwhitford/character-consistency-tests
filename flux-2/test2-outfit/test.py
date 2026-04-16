"""
Test 3: Outfit try-on - FLUX.2

Sends the character photo as input_image plus 3 clothing item images as
input_image_2/3/4. Single call -> one result showing the character wearing
all items.

Install: pip install requests pillow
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

API_KEY = os.environ.get("BFL_API_KEY")
BASE_URL = "https://api.bfl.ai/v1"
HEADERS = {
    "accept": "application/json",
    "x-key": API_KEY,
    "Content-Type": "application/json",
}

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

PROMPT = (
    "The person from image 1 wearing the patchwork knitted jacket from image 2, "
    "the Oakley sunglasses from image 3, and carrying the red bag from image 4. "
    "Photorealistic, natural lighting, full body, same face and body as image 1."
)


def image_to_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def poll_result(polling_url):
    while True:
        time.sleep(2)
        result = requests.get(
            polling_url,
            headers={"accept": "application/json", "x-key": API_KEY},
        ).json()
        status = result.get("status")
        print(f"  Status: {status}")
        if status == "Ready":
            return result["result"]["sample"]
        elif status in ("Error", "Failed"):
            raise RuntimeError(f"Generation failed: {result}")


def main():
    print("Generating outfit try-on...")
    start = time.time()

    print("Encoding images...")
    char_b64 = image_to_b64('character.jpg')
    jacket_b64 = image_to_b64('jacket.jpg')
    glasses_b64 = image_to_b64('glasses.png')
    bag_b64 = image_to_b64('bag.jpg')
    print("Submitting request...")

    submit = requests.post(
        f"{BASE_URL}/flux-2-pro-preview",
        headers=HEADERS,
        json={
            "prompt": PROMPT,
            "input_image": f"data:image/jpeg;base64,{char_b64}",
            "input_image_2": f"data:image/jpeg;base64,{jacket_b64}",
            "input_image_3": f"data:image/png;base64,{glasses_b64}",
            "input_image_4": f"data:image/jpeg;base64,{bag_b64}",
            "output_format": "png",
        },
        timeout=60,
    ).json()

    polling_url = submit.get("polling_url")
    if not polling_url:
        raise RuntimeError(f"No polling URL: {submit}")

    cost_credits = submit.get("cost")
    image_url = poll_result(polling_url)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / "result.png"
    out_path.write_bytes(image_data)
    print(f"Saved: {out_path}")

    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
        "cost_credits": cost_credits,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"Usage: cost={cost_credits} credits, time={elapsed}s")


if __name__ == "__main__":
    main()
