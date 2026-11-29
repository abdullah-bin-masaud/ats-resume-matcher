"""Flask app: a small web page and a JSON API to compare a resume against a job description."""
import io

from flask import Flask, jsonify, render_template, request
from pypdf import PdfReader

from app.matcher import match

MAX_UPLOAD = 5 * 1024 * 1024


def pdf_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/match")
    def api_match():
        """JSON body {job_text, resume_text} or multipart form with job_text + resume (PDF)."""
        if request.is_json:
            body = request.get_json(silent=True) or {}
            job, resume = body.get("job_text", ""), body.get("resume_text", "")
        else:
            job = request.form.get("job_text", "")
            file = request.files.get("resume")
            if file is None or not file.filename:
                return jsonify(error="upload a PDF resume"), 400
            data = file.read()
            if not data.startswith(b"%PDF"):
                return jsonify(error="resume must be a PDF"), 400
            resume = pdf_text(data)
        if len(job.strip()) < 30 or len(resume.strip()) < 30:
            return jsonify(error="job_text and resume must each have some content"), 400
        return jsonify(match(job, resume))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
