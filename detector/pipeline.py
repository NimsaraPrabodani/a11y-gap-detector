from dataclasses import dataclass

from playwright.sync_api import sync_playwright

from .axe_runner import merge, run_axe
from .loader import annotate, check_public_url, get_bbox, is_url, load_page
from .rules import run_all
from .scoring import compute, order


@dataclass
class ScanResult:
    source: str
    categories: dict
    overall: float
    grade: str
    issues: list
    checked: dict
    screenshot: bytes = b""


def scan(source: str, use_ai: bool = False, on_progress=None,
         label: str | None = None, allow_private: bool = False) -> ScanResult:
    """Scan a URL or a local HTML file. `label` is the name shown in reports
    (e.g. the uploaded file name instead of a temp path)."""
    tick = on_progress or (lambda pct, msg: None)
    if is_url(source) and not allow_private:
        check_public_url(source)

    with sync_playwright() as p:
        tick(10, "Launching browser...")
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 800})

            data = load_page(page, source)
            tick(35, "Rendering the page and extracting elements...")

            checked, issues = run_all(data)
            tick(55, "Running accessibility rules...")

            extra = merge(issues, run_axe(page))      # axe-only findings
            for a in extra:
                checked[a.category] += 1
            issues += extra
            tick(70, "Analyzing accessibility issues...")

            for i in issues:                          # fill any missing boxes
                if i.element_id and not i.bbox:
                    i.bbox = get_bbox(page, i.element_id)

            order(issues)
            cats, overall, g = compute(checked, issues)
            tick(80, "Marking issues on the page...")
            shot = annotate(page, issues)

            if use_ai:
                tick(90, "Asking Gemini for explanations and fixes...")
                from .ai_fix import enrich
                enrich(browser, issues)
        finally:
            browser.close()
    return ScanResult(label or source, cats, overall, g, issues, checked, shot)


if __name__ == "__main__":
    import sys
    r = scan(sys.argv[1])
    print(f"Score {r.overall} ({r.grade})  {r.categories}")
    for i in r.issues:
        print(f"#{i.number} [{i.severity}/{i.status}/{i.source}] {i.rule}: {i.message}")
