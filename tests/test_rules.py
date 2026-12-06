from detector.contrast import ratio
from detector.pipeline import scan

def test_black_on_white():
    assert round(ratio((0, 0, 0), (255, 255, 255)), 1) == 21.0

def test_777_on_white_fails():
    assert 4.4 < ratio((119, 119, 119), (255, 255, 255)) < 4.5

def test_seeded_page_finds_planted_issues():
    found = {i.rule for i in scan("tests/pages/seeded1.html").issues}
    assert {"low-contrast", "missing-alt", "missing-label", "small-target", "empty-link",
            "missing-lang", "missing-title", "h1-count", "heading-skip"} <= found