# What was corrected

## Bugs that broke the project
- app.py imported `html_report` which did not exist -> the app crashed on start. Added it.
- `pdf_report()` returned HTML text but the app served it as `application/pdf` -> corrupt downloads. It now returns real PDF bytes (printed with Chromium).
- requirements.txt lacked `google-genai` and `python-dotenv` (AI option crashed) and listed the unused `anthropic`. Fixed.
- ai_fix.py imported the Gemini SDK at module level, so tests/verify needed it. Now lazy.
- Missing/invalid Gemini key was swallowed and retried 3x with sleeps for every issue (~30 s each). Now fails fast with a clear message.

## Correctness / robustness
- Browser leaked if a scan failed (no try/finally). Fixed.
- Uploaded files were scanned and reported under a temp path and never deleted. Now reported under the real file name and removed.
- Fixed 3 s sleep replaced by a bounded network-idle wait; Playwright errors (DNS, refused, bad cert) now give readable messages.
- Very tall pages produced huge screenshots; clipped at 12000 px.
- axe findings showed raw `data-a11y-id` attributes and `axe:rule-id` instead of WCAG numbers. Cleaned and mapped.
- Contrast formula threshold updated to 0.04045 (current WCAG definition).
- Added SSRF guard: localhost / private-network URLs are refused.
- Error traceback is now behind an expander.
- schema.py duplicate import / misplaced field cleaned.

## Housekeeping
- The zip contained `.env` (with a real API key), two virtual environments, `.git`, `.DS_Store`, caches and `lh.json`. None of these belong in a submission. .gitignore completed, `.env.example` added.
- New tests: scoring, merge, reports/PDF, URL guard, HTML sanitiser (14 tests pass).
- README rewritten with setup/run instructions.

## Frontend fix (round 2)
- Score ring, category gauges and sidebar wave showed as raw `<svg ...>` code. They are now embedded as `<img>` data-URI SVGs (with alt text), which Streamlit's Markdown cannot break.
- Added `.streamlit/config.toml` forcing the light theme, so macOS dark mode no longer turns inputs/tabs dark on the light layout.
- Unselected tab text colour set explicitly; sidebar radio dots hidden with selectors that work across Streamlit versions.

## React + Tailwind frontend (round 3)
- Streamlit UI (`app.py`, `.streamlit/`) removed. New `frontend/` (React 18, Vite, Tailwind 3) reproduces the mockup: navy sidebar (Home / Reports / About), URL / HTML-upload tabs, score ring + grade, six category gauges, filterable issue table with expandable details (element HTML, AI explanation, verified fix), annotated screenshot, PDF / HTML / CSV downloads.
- New `api.py` (FastAPI): scans run in a background thread with live progress; results, screenshot and downloads are served per scan id. 2 MB upload limit, max 2 concurrent browsers, last 30 scans kept in memory.
- New `detector/serialize.py` (JSON + CSV with formula-injection guard). Backend (`detector/`), rules, scoring, axe merge, AI layer, reports and eval are unchanged.
- Frontend is keyboard accessible: tablist, aria-current nav, labelled form fields, progress bar and status announcements, scrollable regions focusable, alt text on charts and screenshot.
- Gauge names made accurate: "Touch Target Size" and "Links, Buttons & Page" (mockup said Keyboard / ARIA, which the checks do not measure).
- requirements.txt: Streamlit and pandas removed; fastapi, uvicorn, python-multipart, httpx added.
