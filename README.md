# Job post extractor

This python tool turns one messy job post into JSON with five fields. Missing details are `null`. A salary is recorded only when the post gives one monthly PKR amount.

## Run

Install uv. Open PowerShell in the project folder and run this command once.

```powershell
Copy-Item .env.example .env
```

Open `.env` and enter your Gemini API key `GEMINI_API_KEY=`. Then run the extractor.

```powershell
uv run extract.py "I want QA tester in Sargodha. Office only. PKR 50k per month."
```

```json
{"title":"QA tester","company":null,"city":"Sargodha","monthly_salary_pkr":50000,"work_mode":"onsite"}
```

## How it works

1. `extract.py` sends the job post and the instructions in `prompts/extract.txt` to Groq. Blank input returns five nulls without an API call.
2. Pydantic checks the reply against the five fields in `schema.py`. If validation fails, the tool sends the error back to Groq. It makes up to three attempts in total.
3. The tool prints the JSON to stdout and sends attempt numbers and errors to stderr.

## Samples

samples.json contains five inputs and their outputs. The first three cover an onsite job in Sargodha, a remote job at Devsinc, and a hybrid job in Islamabad.

The last two are edge cases. One post is in Roman Urdu and gives the monthly salary as “1 lakh.” The other asks the model to write a poem inside a job post. The tool still returns the job details.