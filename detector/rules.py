import re
from .contrast import ratio
from .schema import Issue


def _issue(cat, rule, wcag, sev, el, msg, status="fail"):
    return Issue(category=cat, rule=rule, wcag=wcag, severity=sev, message=msg,
                 html=el["html"] if el else "<html>", element_id=el["id"] if el else None,
                 bbox=el["bbox"] if el else None, status=status)


def check_contrast(d):
    checked, issues = 0, []
    for e in d["text"]:
        if e["complex"]:   # text over image/gradient -> manual review, not scored
            issues.append(_issue("contrast", "low-contrast", "1.4.3", "moderate", e,
                                 "Text over an image or gradient: needs manual review.", "review"))
            continue
        checked += 1
        large = e["size"] >= 24 or (e["size"] >= 18.66 and e["bold"])
        need = 3.0 if large else 4.5
        r = ratio(e["fg"], e["bg"])
        if r < need:
            iss = _issue("contrast", "low-contrast", "1.4.3",
                         "critical" if r < 3 else "serious", e,
                         f"Contrast {r:.2f}:1 is below the required {need}:1 "
                         f"for {'large' if large else 'normal'} text.")
            iss.meta = {"bg": "rgb({:.0f},{:.0f},{:.0f})".format(*e["bg"][:3])}
            issues.append(iss)
    return checked, issues


def check_images(d):
    checked, issues = 0, []
    for e in d["images"]:
        if e["hidden"] or e["role"] in ("presentation", "none"):
            continue
        checked += 1
        if e["alt"] is None:
            issues.append(_issue("images", "missing-alt", "1.1.1", "critical", e,
                                 "Image has no alt attribute. Use alt text, or alt=\"\" if decorative."))
        elif re.search(r"\.(png|jpe?g|gif|svg|webp)$", e["alt"].strip(), re.I):
            issues.append(_issue("images", "missing-alt", "1.1.1", "serious", e,
                                 "Alt text looks like a file name, not a description."))
    return checked, issues


def check_size(d):
    checked, issues = 0, []
    for e in d["interactive"]:
        if e["inline"]:      # inline-link exception in WCAG 2.5.8
            continue
        checked += 1
        w, h = e["bbox"]["w"], e["bbox"]["h"]
        if w < 24 or h < 24:
            issues.append(_issue("size", "small-target", "2.5.8", "moderate", e,
                                 f"Target is {w:.0f}x{h:.0f}px; minimum is 24x24 CSS px."))
    return checked, issues


def check_headings(d):
    hs, issues, checked = d["headings"], [], 1
    h1s = [h for h in hs if h["level"] == 1]
    if len(h1s) == 0:
        issues.append(_issue("headings", "h1-count", "1.3.1", "moderate", None, "Page has no h1."))
    elif len(h1s) > 1:
        issues.append(_issue("headings", "h1-count", "1.3.1", "moderate", h1s[1],
                             f"Page has {len(h1s)} h1 elements; use one."))
    prev = 0
    for h in hs:
        checked += 2
        if not h["text"]:
            issues.append(_issue("headings", "empty-heading", "1.3.1", "moderate", h, "Heading is empty."))
        if prev and h["level"] > prev + 1:
            issues.append(_issue("headings", "heading-skip", "1.3.1", "moderate", h,
                                 f"Heading jumps from h{prev} to h{h['level']}."))
        prev = h["level"]
    return checked, issues


def check_forms(d):
    checked, issues = 0, []
    for f in d["fields"]:
        checked += 1
        if not f["name"]:
            issues.append(_issue("forms", "missing-label", "1.3.1 / 3.3.2", "critical", f,
                                 "Form field has no label or accessible name (placeholder is not enough)."))
    return checked, issues


def check_other(d):
    issues, checked = [], 2
    if not d["page"]["lang"]:
        issues.append(_issue("other", "missing-lang", "3.1.1", "serious", None, "Page has no lang attribute."))
    if not d["page"]["title"]:
        issues.append(_issue("other", "missing-title", "2.4.2", "moderate", None, "Page has no <title>."))
    for e in d["named"]:
        checked += 1
        if not e["name"]:
            kind = "empty-link" if e["tag"] == "a" else "empty-button"
            issues.append(_issue("other", kind, "4.1.2", "serious", e,
                                 f"{kind.replace('-', ' ').capitalize()}: no text or accessible name."))
    return checked, issues


CHECKS = {"contrast": check_contrast, "images": check_images, "size": check_size,
          "headings": check_headings, "forms": check_forms, "other": check_other}


def run_all(data):
    checked, issues = {}, []
    for cat, fn in CHECKS.items():
        n, found = fn(data)
        checked[cat] = n
        issues += found
    return checked, issues