"""
Test 3: Outfit try-on - gpt-image-1

Sends the character photo plus 3 clothing item images (jacket, glasses, bag).
Single call: character + all 3 items -> one result image showing the character
wearing all items.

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

    with open("character.jpg", "rb") as char_f, \
         open("jacket.jpg", "rb") as jacket_f, \
         open("glasses.png", "rb") as glasses_f, \
         open("bag.jpg", "rb") as bag_f:

        response = client.images.edit(
            model="gpt-image-1",
            image=[char_f, jacket_f, glasses_f, bag_f],
            prompt=PROMPT,
            size="1024x1024",
        )

    elapsed = round(time.time() - start, 2)

    image_data = base64.b64decode(response.data[0].b64_json)
    out_path = OUTPUT_DIR / "result.png"
    out_path.write_bytes(image_data)
    print(f"Saved: {out_path}")

    usage = response.usage
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "time_seconds": elapsed,
        "input_tokens": usage.input_tokens,
        "input_tokens_details": usage.input_tokens_details.__dict__ if usage.input_tokens_details else {},
        "output_tokens": usage.output_tokens,
    }
    logs = json.loads(USAGE_LOG.read_text()) if USAGE_LOG.exists() else []
    logs.append(log_entry)
    USAGE_LOG.write_text(json.dumps(logs, indent=2))
    print(f"Usage: input={usage.input_tokens} output={usage.output_tokens} time={elapsed}s")


if __name__ == "__main__":
    main()
