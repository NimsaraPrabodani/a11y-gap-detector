from detector.ai_fix import clean


def test_clean_removes_scripts_and_handlers():
    out = clean('```html\n<img src="x" alt="a" onerror="alert(1)"><script>alert(1)</script>\n```')
    assert "script" not in out and "onerror" not in out and 'alt="a"' in out
