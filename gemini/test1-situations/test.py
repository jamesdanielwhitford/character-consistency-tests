"""
Test 2: Character in different situations - Gemini
"""

import os
import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from PIL import Image
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

CHARACTER_PATH = "character.jpg"
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

SITUATIONS = [
    ("scene_01_barista", "The same person from the reference image is working as a barista at an espresso machine in a stylish coffee shop. They are wearing a short-sleeved barista apron over a plain t-shirt, arms fully visible showing their tattoos. They are side-on to the camera, turning their head to smile directly at the camera. The espresso machine is beside them, not blocking them. Warm cafe lighting, photorealistic, advertising photography style. Preserve their face, green hair, tattoos, and identity exactly."),
]


def generate_scene(name, prompt, character):
    print(f"Generating {name}...")
    start = time.time()
    response = client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[prompt, character],
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        ),
    )
    elapsed = round(time.time() - start, 2)

    for part in response.parts:
        if part.inline_data is not None:
            image = part.as_image()
            out_path = OUTPUT_DIR / f"{name}.png"
            image.save(out_path)
            print(f"  Saved: {out_path}")

            usage = response.usage_metadata
            log_entry = {
                "scene": name,
                "timestamp": datetime.utcnow().isoformat(),
                "time_seconds": elapsed,
                "input_tokens": usage.prompt_token_count if usage else None,
                "output_tokens": usage.candidates_token_count if usage else None,
            }
            logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
            logs.append(log_entry)
            USAGE_LOG.write_text(json.dumps(logs, indent=2))
            print(f"  Usage: input={log_entry['input_tokens']} output={log_entry['output_tokens']} time={elapsed}s")

            return out_path

    raise RuntimeError(f"No image in response for {name}")


def main():
    if not os.path.exists(CHARACTER_PATH):
        raise FileNotFoundError(f"Place your character reference image at: {CHARACTER_PATH}")

    character = Image.open(CHARACTER_PATH)

    for name, prompt in SITUATIONS:
        generate_scene(name, prompt, character)
        time.sleep(1)

    print(f"\nDone. {len(SITUATIONS)} scenes saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
