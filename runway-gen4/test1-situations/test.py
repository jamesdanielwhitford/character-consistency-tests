"""
Test 2: Character in different situations - Runway Gen-4
Note: Runway API returns no cost/credit data in task responses.
"""

import os
import time
import base64
import requests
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

CHARACTER_PATH = "character.jpg"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

SITUATIONS = [
    ("scene_01_barista", "The @character is working as a barista at an espresso machine in a stylish coffee shop. They are wearing a short-sleeved barista apron over a plain t-shirt, arms fully visible showing their tattoos. They are side-on to the camera, turning their head to smile directly at the camera. The espresso machine is beside them, not blocking them. Warm cafe lighting, photorealistic, advertising photography style."),
]


def encode_image(path):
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


def generate_scene(name, prompt, character_b64):
    print(f"Generating {name}...")
    start = time.time()
    response = requests.post(
        f"{BASE_URL}/text_to_image",
        headers=HEADERS,
        json={
            "model": "gen4_image",
            "promptText": prompt,
            "ratio": "1080:1920",
            "referenceImages": [
                {
                    "uri": f"data:image/jpeg;base64,{character_b64}",
                    "tag": "character",
                }
            ],
        },
    ).json()

    task_id = response.get("id")
    if not task_id:
        raise RuntimeError(f"No task ID: {response}")

    image_url = poll_task(task_id)
    elapsed = round(time.time() - start, 2)

    image_data = requests.get(image_url).content
    out_path = OUTPUT_DIR / f"{name}.png"
    out_path.write_bytes(image_data)
    print(f"  Saved: {out_path} (time={elapsed}s)")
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
