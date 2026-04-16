# Character Consistency Test Code

Test code for the article [Which AI Image Generator Has the Best Character Consistency?](https://techstackups.com/comparisons/comparing-image-generators-character-consistency/)

We ran three tests across four models to measure how well each one preserves a character's identity across independent image generations.

## Models

| Folder | Model | Provider |
|---|---|---|
| `flux-2/` | FLUX.2 | Black Forest Labs |
| `gemini/` | Gemini 3.1 Flash | Google |
| `gpt-image-1/` | gpt-image-1 | OpenAI |
| `runway-gen4/` | Gen-4 | Runway |

## Tests

Each model folder contains the same three tests:

| Folder | Test | What it does |
|---|---|---|
| `test1-situations/` | Scene placement | Places a reference photo of a real person in a new scene (coffee shop barista) |
| `test2-outfit/` | Virtual try-on | Adds three clothing items (jacket, glasses, bag) to a reference image |
| `test3-animation/` | Walk cycle | Generates 6 independent frames of a pixel art character in walk cycle poses |

## Setup

**1. Install dependencies**

```bash
pip install requests pillow python-dotenv google-genai openai
```

**2. Add your API keys**

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```
BFL_API_KEY=your_bfl_api_key
GEMINI_API_KEY=your_gemini_api_key
RUNWAYML_API_SECRET=your_runwayml_api_secret
OPENAI_API_KEY=your_openai_api_key
```

You only need keys for the models you want to run.

## Running a test

Navigate to the test folder and run the script:

```bash
cd flux-2/test1-situations
python test.py
```

Output images are saved to an `output/` folder inside the test directory.

## Notes

- **Runway test2-outfit** has two scripts. Run `test.py` first (jacket + glasses), then `test2.py` to add the bag in a second pass. This is because Runway Gen-4 supports a maximum of 3 reference images.
- Each test reads your `.env` automatically from the root of this repo, regardless of which subdirectory you run it from.
