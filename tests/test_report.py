from detector.loader import check_public_url
from detector.pipeline import scan
from detector.report import html_report, markdown_report, pdf_report
import pytest


def test_reports_render_and_pdf_is_real_pdf():
    res = scan("tests/pages/seeded1.html")
    assert "Accessibility report" in html_report(res)
    assert "# Accessibility report" in markdown_report(res)
    assert pdf_report(res)[:5] == b"%PDF-"


def test_label_replaces_temp_path():
    assert scan("tests/pages/seeded1.html", label="my page.html").source == "my page.html"


def test_private_urls_are_refused():
    for u in ("http://localhost:8501", "http://127.0.0.1", "http://192.168.1.1/admin"):
        with pytest.raises(RuntimeError):
            check_public_url(u)
