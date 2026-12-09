"""Plain-Python helpers that turn a ScanResult into JSON / CSV (no web framework needed)."""
import csv
import io

CSV_COLUMNS = ["#", "Severity", "Category", "Rule", "WCAG", "Problem", "Status", "Source"]


def issue_to_dict(i) -> dict:
    return {"number": i.number, "severity": i.severity, "category": i.category, "rule": i.rule,
            "wcag": i.wcag, "message": i.message, "status": i.status, "source": i.source,
            "html": i.html, "explanation": i.explanation, "fix": i.fix, "fixStatus": i.fix_status}


def result_to_dict(res) -> dict:
    fails = sum(i.status == "fail" for i in res.issues)
    return {"source": res.source, "overall": res.overall, "grade": res.grade,
            "categories": res.categories, "checked": res.checked,
            "failCount": fails, "reviewCount": len(res.issues) - fails,
            "hasScreenshot": bool(res.screenshot),
            "issues": [issue_to_dict(i) for i in res.issues]}


def _safe(cell) -> str:
    """Stop spreadsheet formula injection (a cell starting with = + - @)."""
    text = str(cell)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def issues_csv(res) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLUMNS)
    for i in res.issues:
        w.writerow([_safe(c) for c in (i.number, i.severity.capitalize(), i.category, i.rule,
                                       i.wcag, i.message, i.status, i.source.capitalize())])
    return buf.getvalue()
