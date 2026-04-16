"""
Test 1: Animation walk cycle - gpt-image-1

Sends the standing pink sprite as identity reference plus a text description
of each walk cycle pose. 6 independent calls, no chaining.
Each call: sprite + pose prompt -> one frame.

Install: pip install openai pillow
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


def generate_frame(name, prompt):
    print(f"Generating {name}...")
    start = time.time()
    with open(SPRITE_PATH, "rb") as sprite_file:
        response = client.images.edit(
            model="gpt-image-1",
            image=sprite_file,
            prompt=prompt,
            input_fidelity="high",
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
        "frame": name,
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
    if not os.path.exists(SPRITE_PATH):
        raise FileNotFoundError(f"Place the standing pink sprite at: {SPRITE_PATH}")

    for name, prompt in WALK_FRAMES:
        generate_frame(name, prompt)
        time.sleep(1)

    print(f"\nDone. {len(WALK_FRAMES)} frames saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
