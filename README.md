# A11y Gap Detector

Scan a web page or an HTML file for accessibility problems. You get a weighted score
and grade, an annotated screenshot, and PDF / HTML / CSV reports. Optional AI (Gemini)
explanations and fix drafts; every fix is re-checked by the same rule before it is shown.

**Stack:** Python (Playwright + axe-core, FastAPI) backend, React + Tailwind (Vite) frontend.

## Setup (macOS / Linux)

```bash
# backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env            # only needed for the AI option; add your Gemini key

# frontend
cd frontend && npm install && cd ..
```

## Run (development, two terminals)

```bash
# terminal 1, project root, venv active
uvicorn api:app --reload --port 8000

# terminal 2
cd frontend && npm run dev      # open http://localhost:5173
```

## Run (single server)

```bash
cd frontend && npm run build && cd ..
uvicorn api:app --port 8000     # open http://localhost:8000
```

## Other commands

```bash
python -m detector.pipeline tests/pages/seeded1.html   # scan from the command line
python eval.py                                         # evaluation on the seeded test page
pytest                                                 # tests
```

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/scans` | start a scan (form: `url` or `file`, `use_ai`) -> `{id}` |
| GET | `/api/scans/{id}` | status, progress and (when done) the result JSON |
| GET | `/api/scans` | finished scans (Reports page) |
| GET | `/api/scans/{id}/screenshot` `/issues.csv` `/report.html` `/report.pdf` | downloads |

## How it works

1. Playwright renders the page; `extract.js` collects text, images, targets, headings, fields.
2. Custom rules check contrast, image alt, target size, headings, form labels, lang/title, empty links/buttons.
3. axe-core runs on the same page; findings are merged (no double counting).
4. Weighted score: contrast 25, images 20, forms 20, size 15, headings 10, other 10. Grades A 90+, B 80s, C 70s, D 60s, F below.
5. "Needs manual review" items (text over images/gradients) are listed but never lower the score.

Only automatically testable rules are checked. The score is not a WCAG conformance result.
Scans are kept in server memory only (last 30) and are lost when the server restarts.

## Author

Nimsara Prabodani
