"""
Test 2: Character in different situations - gpt-image-1
"""

import os
import time
import base64
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

CHARACTER_PATH = "character.jpg"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

SITUATIONS = [
    ("scene_01_barista", "The same person from the reference image is working as a barista at an espresso machine in a stylish coffee shop. They are wearing a short-sleeved barista apron over a plain t-shirt, arms fully visible showing their tattoos. They are side-on to the camera, turning their head to smile directly at the camera. The espresso machine is beside them, not blocking them. Warm cafe lighting, photorealistic, advertising photography style. Preserve their face, green hair, tattoos, and identity exactly."),
]


def generate_scene(name, prompt, character_path):
    print(f"Generating {name}...")
    start = time.time()
    with open(character_path, "rb") as char_file:
        response = client.images.edit(
            model="gpt-image-1",
            image=char_file,
            prompt=prompt,
            size="1024x1024",
        )
    elapsed = round(time.time() - start, 2)

    image_b64 = response.data[0].b64_json
    image_data = base64.b64decode(image_b64)
    out_path = OUTPUT_DIR / f"{name}.png"
    out_path.write_bytes(image_data)
    print(f"  Saved: {out_path}")

    usage = response.usage
    log_entry = {
        "scene": name,
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
        "input_tokens": usage.input_tokens,
        "input_tokens_details": usage.input_tokens_details.__dict__ if usage.input_tokens_details else {},
        "output_tokens": usage.output_tokens,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"  Usage: input={usage.input_tokens} output={usage.output_tokens} time={elapsed}s")

    return out_path


def main():
    if not os.path.exists(CHARACTER_PATH):
        raise FileNotFoundError(f"Place your character reference image at: {CHARACTER_PATH}")

    for name, prompt in SITUATIONS:
        generate_scene(name, prompt, CHARACTER_PATH)
        time.sleep(1)

    print(f"\nDone. {len(SITUATIONS)} scenes saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
