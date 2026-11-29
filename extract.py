import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import APIError, Groq
from pydantic import ValidationError

from schema import Extracted


def ask(text):
    # If input no text it will show all five details are missing.
    if not text.strip():
        return Extracted(
            title=None,
            company=None,
            city=None,
            monthly_salary_pkr=None,
            work_mode=None,
        )

    # Load the API key and model name from the .env
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        sys.exit("Add GROQ_API_KEY to your .env file.")

    client = Groq(max_retries=0, timeout=30)

    # The system message contains rules.
    prompt_file = Path(__file__).parent / "prompts" / "extract.txt"
    messages = [
        {"role": "system", "content": prompt_file.read_text(encoding="utf-8")},
        {"role": "user", "content": text},
    ]

    # range(1, 4) gives us three attempts
    for attempt in range(1, 4):
        # Send progress to stderr so the final JSON stays separate.
        print(f"Attempt {attempt}/3", file=sys.stderr)

        # Ask Groq to return JSON with the fields defined in schema.py.
        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "job_post",
                    "strict": True,
                    "schema": Extracted.model_json_schema(),
                },
            },
        )

        reply = response.choices[0].message.content or ""
        try:
            # A valid reply ends the loop immediately.
            return Extracted.model_validate_json(reply)
        except ValidationError as error:
            # Keep the failed reply and its error so Groq can correct it.
            print(error, file=sys.stderr)
            messages.append({"role": "assistant", "content": reply})
            messages.append({"role": "user", "content": str(error)})

    # We reach this line only if all three replies fail validation.
    sys.exit("Could not extract valid JSON after 3 attempts.")


if __name__ == "__main__":
    # The command needs one job post in quotes after the file name.
    if len(sys.argv) != 2:
        sys.exit('Usage: uv run extract.py "your job post"')

    try:
        # sys.argv[1] is the job post you typed in the terminal.
        job = ask(sys.argv[1])
    except APIError as error:
        # Show a short message if the request to Groq fails.
        sys.exit(f"Groq request failed: {type(error).__name__}")

    # Print the checked job details as JSON.
    print(job.model_dump_json())