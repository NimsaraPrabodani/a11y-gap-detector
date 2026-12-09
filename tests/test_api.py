import pytest

pytest.importorskip("fastapi")
pytest.importorskip("multipart")
from fastapi.testclient import TestClient  # noqa: E402

import api  # noqa: E402

client = TestClient(api.app)


def _wait(scan_id, tries=120):
    import time
    for _ in range(tries):
        j = client.get(f"/api/scans/{scan_id}").json()
        if j["status"] in ("done", "error"):
            return j
        time.sleep(0.5)
    raise AssertionError("scan did not finish")


def test_upload_scan_and_downloads():
    with open("tests/pages/seeded1.html", "rb") as f:
        r = client.post("/api/scans", files={"file": ("seeded1.html", f, "text/html")})
    assert r.status_code == 200
    sid = r.json()["id"]
    job = _wait(sid)
    assert job["status"] == "done" and job["source"] == "seeded1.html"
    assert job["result"]["failCount"] == 10
    assert client.get(f"/api/scans/{sid}/screenshot").content[:4] == b"\x89PNG"
    assert client.get(f"/api/scans/{sid}/issues.csv").text.startswith("#,Severity")
    assert client.get(f"/api/scans/{sid}/report.pdf").content[:5] == b"%PDF-"
    assert any(h["id"] == sid for h in client.get("/api/scans").json())


def test_validation_errors():
    assert client.post("/api/scans", data={"url": ""}).status_code == 400
    bad = client.post("/api/scans", files={"file": ("x.txt", b"hi", "text/plain")})
    assert bad.status_code == 400
    assert client.get("/api/scans/nope").status_code == 404


def test_private_url_fails_the_job():
    sid = client.post("/api/scans", data={"url": "http://127.0.0.1:9"}).json()["id"]
    job = _wait(sid)
    assert job["status"] == "error" and "not allowed" in job["error"]
