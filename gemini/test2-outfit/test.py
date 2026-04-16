"""
Test 3: Outfit try-on - Gemini 3.1 Flash

Sends the character photo plus 3 clothing item images as parts in a single
content request. Single call -> one result showing the character wearing
all items.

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

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)
USAGE_LOG = Path("usage.json")

PROMPT = (
    "The person from the first image wearing the patchwork knitted jacket from the second image, "
    "the Oakley sunglasses from the third image, and carrying the red bag from the fourth image. "
    "Photorealistic, natural lighting, full body, same face and body as the first image."
)


def main():
    print("Generating outfit try-on...")
    start = time.time()

    character = Image.open("character.jpg")
    jacket = Image.open("jacket.jpg")
    glasses = Image.open("glasses.png")
    bag = Image.open("bag.jpg")

    response = client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[PROMPT, character, jacket, glasses, bag],
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        ),
    )
    elapsed = round(time.time() - start, 2)

    for part in response.parts:
        if part.inline_data is not None:
            image = part.as_image()
            out_path = OUTPUT_DIR / "result.png"
            image.save(out_path)
            print(f"Saved: {out_path}")

            usage = response.usage_metadata
            log_entry = {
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
            print(f"Usage: prompt={usage.prompt_token_count} output={usage.candidates_token_count} time={elapsed}s")
            return

    raise RuntimeError("No image in response")


if __name__ == "__main__":
    main()
