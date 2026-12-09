import json

from detector.pipeline import scan
from detector.serialize import issues_csv, result_to_dict


def test_result_is_json_serialisable_and_complete():
    d = result_to_dict(scan("tests/pages/seeded1.html"))
    json.dumps(d)                                   # must not raise
    assert d["failCount"] == 10 and d["grade"] == "F" and d["hasScreenshot"]
    assert {"number", "severity", "category", "rule", "wcag", "message", "html", "fixStatus"} <= d["issues"][0].keys()


def test_csv_has_header_and_one_row_per_issue():
    res = scan("tests/pages/seeded1.html")
    lines = issues_csv(res).strip().splitlines()
    assert lines[0].startswith("#,Severity,Category") and len(lines) == len(res.issues) + 1
