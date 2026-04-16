"""
Test 1: Animation walk cycle - FLUX.2

Sends the standing pink sprite as identity reference (input_image) plus a
text description of each walk cycle pose. 6 independent calls, no chaining.
Each call: sprite + pose prompt -> one frame.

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

SPRITE_PATH = "sprite.png"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

STYLE = (
    "Pink pixel art sprite character. Same design as the reference image: "
    "same colours, same shape, same pixel art style. "
    "Transparent background. Single character centered in frame."
)

WALK_FRAMES = [
    (
        "frame_01",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "left leg stepped forward, right leg back, right arm swung forward, left arm back. " + STYLE
    ),
    (
        "frame_02",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "left foot planting on the ground, legs drawing toward neutral, slight body dip downward, "
        "arms moving toward center. " + STYLE
    ),
    (
        "frame_03",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "passing position, both legs at center beneath the body, body at its lowest point, "
        "arms at sides. " + STYLE
    ),
    (
        "frame_04",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "right leg stepped forward, left leg back, left arm swung forward, right arm back. " + STYLE
    ),
    (
        "frame_05",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "right foot planting on the ground, legs drawing toward neutral, slight body dip downward, "
        "arms moving toward center. " + STYLE
    ),
    (
        "frame_06",
        "Generate the pink pixel art character from the reference image in a walk cycle pose: "
        "passing position, both legs at center beneath the body, body at its lowest point, "
        "arms at sides. Cycle complete. " + STYLE
    ),
]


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


def generate_frame(name, prompt, sprite_b64):
    print(f"Generating {name}...")
    start = time.time()
    submit = requests.post(
        f"{BASE_URL}/flux-2-pro-preview",
        headers=HEADERS,
        json={
            "prompt": prompt,
            "input_image": f"data:image/png;base64,{sprite_b64}",
        },
    ).json()

    polling_url = submit.get("polling_url")
    if not polling_url:
        raise RuntimeError(f"No polling URL: {submit}")

    cost_credits = submit.get("cost")
    image_url = poll_result(polling_url)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / f"{name}.png"
    out_path.write_bytes(image_data)
    print(f"  Saved: {out_path}")

    log_entry = {
        "frame": name,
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
    if not os.path.exists(SPRITE_PATH):
        raise FileNotFoundError(f"Place the standing pink sprite at: {SPRITE_PATH}")

    sprite_b64 = image_to_b64(SPRITE_PATH)

    for name, prompt in WALK_FRAMES:
        generate_frame(name, prompt, sprite_b64)
        time.sleep(1)

    print(f"\nDone. {len(WALK_FRAMES)} frames saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
