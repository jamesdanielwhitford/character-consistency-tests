"""
Test 1: Animation walk cycle - Gemini 3.1 Flash

Sends the standing pink sprite as identity reference plus a text description
of each walk cycle pose. 6 independent calls, no chaining.
Each call: sprite + pose prompt -> one frame.

Install: pip install google-genai pillow
"""

import os
import time
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from PIL import Image
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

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


def generate_frame(name, prompt, sprite):
    print(f"Generating {name}...")
    start = time.time()
    response = client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[prompt, sprite],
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
                "frame": name,
                "timestamp": datetime.utcnow().isoformat(),
                "time_seconds": elapsed,
                "prompt_token_count": usage.prompt_token_count,
                "candidates_token_count": usage.candidates_token_count,
                "total_token_count": usage.total_token_count,
                "thoughts_token_count": usage.thoughts_token_count,
                "cached_content_token_count": usage.cached_content_token_count,
            }
            logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
            logs.append(log_entry)
            USAGE_LOG.write_text(json.dumps(logs, indent=2))
            print(f"  Usage: prompt={usage.prompt_token_count} output={usage.candidates_token_count} total={usage.total_token_count} time={elapsed}s")

            return out_path

    raise RuntimeError(f"No image in response for {name}")


def main():
    if not os.path.exists(SPRITE_PATH):
        raise FileNotFoundError(f"Place the standing pink sprite at: {SPRITE_PATH}")

    sprite = Image.open(SPRITE_PATH)

    for name, prompt in WALK_FRAMES:
        generate_frame(name, prompt, sprite)
        time.sleep(1)

    print(f"\nDone. {len(WALK_FRAMES)} frames saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
