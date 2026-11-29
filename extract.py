import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError
from pydantic import ValidationError

from schema import Extracted


def ask(text):
    # if job post is empty, return default values
    if not text.strip():
        return Extracted(
            title=None,
            company=None,
            city=None,
            monthly_salary_pkr=None,
            work_mode=None,
        )

    # Read the Gemini key from the local .env file.
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Add GEMINI_API_KEY to your .env file.")

    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    prompt_file = Path(__file__).parent / "prompts" / "extract.txt"
    rules = prompt_file.read_text(encoding="utf-8")
    message = text

    for attempt in range(1, 4):
        # Keep progress messages.
        print(f"Attempt {attempt}/3", file=sys.stderr)

        # Give Gemini the job post, the rules and the expected JSON format.
        response = client.models.generate_content(
            model=model,
            contents=message,
            config={
                "system_instruction": rules,
                "response_mime_type": "application/json",
                "response_json_schema": Extracted.model_json_schema(),
            },
        )

        reply = response.text or ""
        try:
            # Return as soon as the reply passes validation.
            return Extracted.model_validate_json(reply)
        except ValidationError as error:
            print(error, file=sys.stderr)
            # Keep the original post and show Gemini what went wrong.
            message = f"{text}\n\nPrevious reply:\n{reply}\n\nValidation error:\n{error}"

    sys.exit("Could not extract valid JSON after 3 attempts.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run extract.py "your job post"')

    try:
        job = ask(sys.argv[1])
    except APIError as error:
        sys.exit(f"Gemini request failed: {error.code} {error.status}")

    print(job.model_dump_json())