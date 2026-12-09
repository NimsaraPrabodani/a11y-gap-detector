from playwright.sync_api import sync_playwright
from detector.ai_fix import verify
from detector.schema import Issue

def test_verify_good_and_bad_fix():
    iss = Issue(category="images", rule="missing-alt", wcag="1.1.1", severity="critical",
                message="", element_id="5")
    with sync_playwright() as p:
        b = p.chromium.launch()
        assert verify(b, iss, '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" width="50" height="50" alt="Team photo">')
        assert not verify(b, iss, '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" width="50" height="50">')
        b.close()