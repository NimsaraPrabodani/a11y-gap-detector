import base64
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright

env = Environment(loader=FileSystemLoader(Path(__file__).parent.parent / "templates"),
                  autoescape=select_autoescape(enabled_extensions=("html", "j2")))


def html_report(res) -> str:
    """Self-contained HTML report (screenshot embedded as a data URI)."""
    shot = base64.b64encode(res.screenshot).decode() if res.screenshot else ""
    return env.get_template("report.html.j2").render(res=res, shot=shot)


def pdf_report(res) -> bytes:
    """Real PDF bytes, printed from the HTML report with headless Chromium."""
    html = html_report(res)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.set_content(html)
            return page.pdf(format="A4", print_background=True,
                            margin={"top": "15mm", "bottom": "15mm", "left": "12mm", "right": "12mm"})
        finally:
            browser.close()


def markdown_report(res) -> str:
    lines = ["# Accessibility report", f"Source: {res.source}", "",
             f"**Score: {res.overall}/100, grade {res.grade}**", "",
             "| Category | Score |", "|---|---|"]
    lines += [f"| {c} | {s} |" for c, s in res.categories.items()]
    lines += ["", "## Issues"]
    for i in res.issues:
        tag = " (needs manual review)" if i.status == "review" else ""
        lines += [f"### #{i.number} {i.rule}, {i.severity}{tag}",
                  f"{i.message} (WCAG {i.wcag}, source: {i.source})", ""]
        if i.explanation:
            lines += [f"**Why it matters:** {i.explanation}", ""]
        lines += ["```html", i.html, "```"]
        if i.fix_status == "verified":
            lines += ["**Suggested fix (re-checked, passes):**", "```html", i.fix, "```"]
        elif i.fix_status == "unverified":
            lines += ["_A fix was drafted but failed the re-check, so it is not shown (unverified)._"]
        lines.append("")
    return "\n".join(lines)
