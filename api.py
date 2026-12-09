"""HTTP API for the React frontend.

Run:  uvicorn api:app --port 8000
A scan runs in a background thread; the browser polls GET /api/scans/{id} for progress.
"""
import os
import tempfile
import threading
import time
import uuid
from collections import OrderedDict
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from detector.pipeline import scan
from detector.report import html_report, pdf_report
from detector.serialize import issues_csv, result_to_dict

load_dotenv()

ROOT = Path(__file__).parent
DIST = ROOT / "frontend" / "dist"
MAX_UPLOAD = 2 * 1024 * 1024        # 2 MB
MAX_JOBS = 30                       # finished scans kept in memory
SLOTS = threading.BoundedSemaphore(2)   # at most 2 browsers at once

app = FastAPI(title="A11y Gap Detector API")
JOBS: "OrderedDict[str, dict]" = OrderedDict()
LOCK = threading.Lock()


def _new_job(label: str) -> dict:
    job = {"id": uuid.uuid4().hex[:12], "label": label, "status": "queued", "progress": 0,
           "message": "Queued...", "result": None, "error": "", "created": time.time(),
           "time": time.strftime("%d %b %Y, %H:%M"), "files": {}}
    with LOCK:
        JOBS[job["id"]] = job
        while len(JOBS) > MAX_JOBS:
            JOBS.popitem(last=False)
    return job


def _run(job: dict, source: str, use_ai: bool, tmp_path: str | None):
    def tick(pct, msg):
        job.update(progress=pct, message=msg)
    try:
        with SLOTS:
            job["status"] = "running"
            job["message"] = "Starting..."
            res = scan(source, use_ai=use_ai, on_progress=tick, label=job["label"])
        job.update(result=res, status="done", progress=100, message="Scan complete")
    except Exception as e:      # bad URL, blocked site, timeout ...
        job.update(status="error", error=str(e) or e.__class__.__name__, message="Scan failed")
    finally:
        if tmp_path:
            Path(tmp_path).unlink(missing_ok=True)


def _get(scan_id: str) -> dict:
    job = JOBS.get(scan_id)
    if not job:
        raise HTTPException(404, "Scan not found (the server may have restarted).")
    return job


def _done(scan_id: str) -> dict:
    job = _get(scan_id)
    if job["status"] != "done":
        raise HTTPException(409, "Scan is not finished yet.")
    return job


def _download(data, media_type: str, filename: str) -> Response:
    return Response(content=data, media_type=media_type,
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@app.get("/api/health")
def health():
    return {"ok": True, "ai_configured": bool(os.getenv("GEMINI_API_KEY"))}


@app.post("/api/scans")
def create_scan(url: str | None = Form(None), use_ai: bool = Form(False),
                file: UploadFile | None = File(None)):
    if use_ai and not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(400, "AI option needs GEMINI_API_KEY in your .env file.")

    tmp_path = None
    if file is not None and file.filename:
        if not file.filename.lower().endswith((".html", ".htm")):
            raise HTTPException(400, "Please upload an .html or .htm file.")
        data = file.file.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise HTTPException(400, "File is larger than 2 MB.")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp:
            tmp.write(data)
        tmp_path, source, label = tmp.name, tmp.name, file.filename
    else:
        target = (url or "").strip()
        if not target:
            raise HTTPException(400, "Enter a page address first, for example https://example.com")
        if not target.startswith(("http://", "https://")):
            target = "https://" + target
        source = label = target

    job = _new_job(label)
    threading.Thread(target=_run, args=(job, source, use_ai, tmp_path), daemon=True).start()
    return {"id": job["id"]}


@app.get("/api/scans")
def list_scans():
    rows = [{"id": j["id"], "source": j["label"], "time": j["time"], "overall": j["result"].overall,
             "grade": j["result"].grade,
             "issues": sum(i.status == "fail" for i in j["result"].issues)}
            for j in reversed(JOBS.values()) if j["status"] == "done"]
    return rows


@app.get("/api/scans/{scan_id}")
def get_scan(scan_id: str):
    job = _get(scan_id)
    out = {k: job[k] for k in ("id", "status", "progress", "message", "error", "time")}
    out["source"] = job["label"]
    out["result"] = result_to_dict(job["result"]) if job["status"] == "done" else None
    return out


@app.get("/api/scans/{scan_id}/screenshot")
def screenshot(scan_id: str):
    res = _done(scan_id)["result"]
    if not res.screenshot:
        raise HTTPException(404, "No screenshot.")
    return Response(content=res.screenshot, media_type="image/png")


@app.get("/api/scans/{scan_id}/issues.csv")
def csv_report(scan_id: str):
    return _download(issues_csv(_done(scan_id)["result"]), "text/csv", "a11y-issues.csv")


@app.get("/api/scans/{scan_id}/report.html")
def html_download(scan_id: str):
    return _download(html_report(_done(scan_id)["result"]), "text/html", "a11y-report.html")


@app.get("/api/scans/{scan_id}/report.pdf")
def pdf_download(scan_id: str):
    job = _done(scan_id)
    if "pdf" not in job["files"]:           # built on first request, then cached
        job["files"]["pdf"] = pdf_report(job["result"])
    return _download(job["files"]["pdf"], "application/pdf", "a11y-report.pdf")


if DIST.exists():       # production: serve the built React app from the same server
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
