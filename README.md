# ATS Resume Matcher

A small Flask web app and JSON API that compares a resume (PDF) with a job description the way an
applicant tracking system (ATS) does: it finds the skills the job asks for, checks which ones the resume shows,
and gives a weighted match score with concrete tips.

![CI](https://github.com/abdullah-bin-masaud/ats-resume-matcher/actions/workflows/ci.yml/badge.svg)

## What it does
- Extracts **required** and **nice-to-have** skills from a job post (sentences with "plus", "preferred", "bonus"
  count as nice-to-have) and the minimum years of experience
- Reads the resume PDF and finds which of those skills it shows
- Scores the match (required skills count double) and lists matched skills, missing skills and tips
- Avoids common false matches (for example the word "go" is only counted as the Go language when it is used that way)

## Tech
Python · Flask · REST API · pypdf · pytest · Docker · GitHub Actions CI

## Run it
```bash
pip install -r requirements.txt
flask --app app:create_app run      # open http://127.0.0.1:5000
pytest -q                           # run the tests
```
With Docker:
```bash
docker build -t ats-matcher .
docker run -p 8000:8000 ats-matcher  # open http://127.0.0.1:8000
```

## API
`POST /api/match` with JSON `{"job_text": "...", "resume_text": "..."}` or a multipart form with `job_text` and a
`resume` PDF file. Response:
```json
{"score": 78, "verdict": "strong", "matched": ["Python", "Flask", "SQL"], "missing_must": ["Django"],
 "missing_nice": ["Docker"], "years_required": 1, "tips": ["Add 'Django' to your skills or a project bullet if you have used it."]}
```
`GET /health` returns `{"status": "ok"}`.

## Project structure
```
app/__init__.py     Flask app factory, routes, PDF text extraction
app/matcher.py      skill vocabulary, requirement extraction, scoring
app/templates/      single-page UI
tests/              pytest unit + API tests
```

## Testing
```bash
pytest -q        # 5 tests
```
They cover required vs nice-to-have extraction, false matches on short words, scoring and gaps, the JSON API
with input validation, and the health check. CI runs them on every push.

## Limitations
- Skills come from a fixed vocabulary, so skills outside it are not detected.
- Matching is keyword-based: it does not understand synonyms it was not given or judge how strong the
  experience is.
- Scanned (image-only) PDFs have no text layer and are not supported.

## License
MIT
