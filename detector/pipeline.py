from dataclasses import dataclass, field
from playwright.sync_api import sync_playwright
from .loader import load_page, annotate, get_bbox
from .rules import run_all
from .axe_runner import run_axe, merge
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


def scan(source: str) -> ScanResult:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        data = load_page(page, source)
        checked, issues = run_all(data)

        extra = merge(issues, run_axe(page))      # axe-only findings
        for a in extra:
            checked[a.category] += 1
        issues += extra

        for i in issues:                          # fill any missing boxes
            if i.element_id and not i.bbox:
                i.bbox = get_bbox(page, i.element_id)

        order(issues)
        cats, overall, g = compute(checked, issues)
        shot = annotate(page, issues)
        browser.close()
    return ScanResult(source, cats, overall, g, issues, checked, shot)


if __name__ == "__main__":
    import sys
    r = scan(sys.argv[1])
    print(f"Score {r.overall} ({r.grade})  {r.categories}")
    for i in r.issues:
        print(f"#{i.number} [{i.severity}/{i.status}/{i.source}] {i.rule}: {i.message}")