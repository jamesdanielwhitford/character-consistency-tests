"""
Probe script: inspect Gemini 3.1 Flash image generation response structure.

Sends a single-image request (no pose transfer, just a simple prompt) and
pretty-prints the full response object so we can see what usage/metadata
fields are available before wiring up the real test.

Run from this directory:
    GEMINI_API_KEY=... python probe.py
"""

import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

response = client.models.generate_content(
    model="gemini-3.1-flash-image-preview",
    contents=["Generate a small red circle on a white background."],
    config=types.GenerateContentConfig(
        response_modalities=["IMAGE"],
    ),
)

print("=== response type ===")
print(type(response))

print("\n=== dir(response) ===")
print([attr for attr in dir(response) if not attr.startswith("_")])

print("\n=== usage_metadata ===")
usage = getattr(response, "usage_metadata", None)
print(usage)
if usage:
    print("\n  dir(usage_metadata):", [attr for attr in dir(usage) if not attr.startswith("_")])

print("\n=== candidates ===")
for i, candidate in enumerate(response.candidates or []):
    print(f"  candidate[{i}]:", candidate)
    finish = getattr(candidate, "finish_reason", None)
    print(f"    finish_reason: {finish}")

print("\n=== parts ===")
for i, part in enumerate(response.parts or []):
    print(f"  part[{i}] type:", type(part))
    print(f"  part[{i}] has inline_data:", part.inline_data is not None)
    if part.text:
        print(f"  part[{i}] text:", part.text[:200])

print("\n=== Done ===")
