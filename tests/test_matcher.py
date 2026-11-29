import io

from app import create_app
from app.matcher import extract_requirements, find_skills, match

JOB = ("We are hiring a Junior Backend Developer. You must know Python, Flask or Django, REST APIs and SQL. "
       "Docker is a plus. 0-1 years of experience.")
RESUME = "Computer engineer. Built Flask REST APIs in Python with MySQL and SQL queries. Git, Linux."


def test_extract_splits_required_and_nice_to_have():
    req = extract_requirements(JOB)
    assert {"Python", "Flask", "Django", "REST API", "SQL"} <= set(req.must)
    assert req.nice == ["Docker"]
    assert req.years == 0


def test_short_words_are_not_false_matches():
    assert "Go" not in find_skills("You will go the extra mile")
    assert "Go" in find_skills("Golang developer")


def test_match_scores_and_lists_gaps():
    res = match(JOB, RESUME)
    assert set(res["matched"]) >= {"Python", "Flask", "REST API", "SQL"}
    assert res["missing_must"] == ["Django"] and res["missing_nice"] == ["Docker"]
    assert res["verdict"] in ("good", "strong") and res["tips"]


def test_api_json_and_validation():
    client = create_app().test_client()
    ok = client.post("/api/match", json={"job_text": JOB, "resume_text": RESUME})
    assert ok.status_code == 200 and ok.get_json()["score"] > 0
    bad = client.post("/api/match", json={"job_text": "x", "resume_text": "y"})
    assert bad.status_code == 400
    not_pdf = client.post("/api/match", data={"job_text": JOB, "resume": (io.BytesIO(b"hello"), "cv.pdf")},
                          content_type="multipart/form-data")
    assert not_pdf.status_code == 400


def test_health():
    assert create_app().test_client().get("/health").get_json() == {"status": "ok"}
