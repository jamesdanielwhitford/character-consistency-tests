"""
Test 2: Character in different situations - FLUX.2
Multi-reference: pass the character photo as input_image.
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

CHARACTER_PATH = "character.jpg"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

SITUATIONS = [
    ("scene_01_barista", "The same person from the reference image is working as a barista at an espresso machine in a stylish coffee shop. They are wearing a short-sleeved barista apron over a plain t-shirt, arms fully visible showing their tattoos. They are side-on to the camera, turning their head to smile directly at the camera. The espresso machine is beside them, not blocking them. Warm cafe lighting, photorealistic, advertising photography style. Preserve their face, green hair, tattoos, and identity exactly."),
]


def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def poll_result(polling_url):
    while True:
        time.sleep(2)
        result = requests.get(polling_url, headers={"accept": "application/json", "x-key": API_KEY}).json()
        status = result.get("status")
        print(f"  Status: {status}")
        if status == "Ready":
            return result["result"]["sample"]
        elif status in ("Error", "Failed"):
            raise RuntimeError(f"Generation failed: {result}")


def generate_scene(name, prompt, character_b64):
    print(f"Generating {name}...")
    start = time.time()
    response = requests.post(
        f"{BASE_URL}/flux-2-pro-preview",
        headers=HEADERS,
        json={
            "prompt": prompt,
            "input_image": f"data:image/jpeg;base64,{character_b64}",
        },
    ).json()

    polling_url = response.get("polling_url")
    if not polling_url:
        raise RuntimeError(f"No polling URL: {response}")

    cost_credits = response.get("cost")
    image_url = poll_result(polling_url)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / f"{name}.png"
    out_path.write_bytes(image_data)
    print(f"  Saved: {out_path}")

    log_entry = {
        "scene": name,
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
        "cost_credits": cost_credits,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"  Usage: cost={cost_credits} credits, time={elapsed}s")

    return out_path


def main():
    if not os.path.exists(CHARACTER_PATH):
        raise FileNotFoundError(f"Place your character reference image at: {CHARACTER_PATH}")

    character_b64 = encode_image(CHARACTER_PATH)

    for name, prompt in SITUATIONS:
        generate_scene(name, prompt, character_b64)
        time.sleep(1)

    print(f"\nDone. {len(SITUATIONS)} scenes saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
