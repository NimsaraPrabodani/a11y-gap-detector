import re
from .loader import HERE, get_bbox
from .schema import Issue

# axe rule id -> (category, our rule name)
AXE_MAP = {
    "color-contrast": ("contrast", "low-contrast"),
    "image-alt": ("images", "missing-alt"),
    "input-image-alt": ("images", "missing-alt"),
    "label": ("forms", "missing-label"),
    "select-name": ("forms", "missing-label"),
    "target-size": ("size", "small-target"),
    "heading-order": ("headings", "heading-skip"),
    "page-has-heading-one": ("headings", "h1-count"),
    "empty-heading": ("headings", "empty-heading"),
    "link-name": ("other", "empty-link"),
    "button-name": ("other", "empty-button"),
    "html-has-lang": ("other", "missing-lang"),
    "document-title": ("other", "missing-title"),
}
AXE_WCAG = {
    "color-contrast": "1.4.3", "image-alt": "1.1.1", "input-image-alt": "1.1.1",
    "label": "1.3.1 / 3.3.2", "select-name": "1.3.1 / 4.1.2", "target-size": "2.5.8",
    "heading-order": "1.3.1", "page-has-heading-one": "1.3.1", "empty-heading": "1.3.1",
    "link-name": "4.1.2 / 2.4.4", "button-name": "4.1.2", "html-has-lang": "3.1.1",
    "document-title": "2.4.2",
}
STRIP_ID = re.compile(r' data-a11y-id="\d+"')
SEV = {"critical": "critical", "serious": "serious", "moderate": "moderate", "minor": "moderate"}

AXE_JS = """() => axe.run(document, {runOnly: {type: 'tag',
  values: ['wcag2a', 'wcag2aa', 'wcag22aa']}})"""
ID_JS = "(sel) => { const e = document.querySelector(sel); return e ? e.getAttribute('data-a11y-id') : null; }"


def run_axe(page) -> list[Issue]:
    try:
        page.add_script_tag(path=str(HERE / "axe.min.js"))
        res = page.evaluate(AXE_JS)
    except Exception as e:  # some sites block script injection (CSP)
        print(f"[axe] skipped: {str(e).splitlines()[0]}")
        return []
    out = []
    for v in res["violations"]:
        if v["id"] not in AXE_MAP:
            continue
        cat, rule = AXE_MAP[v["id"]]
        for node in v["nodes"]:
            m = re.search(r'data-a11y-id="(\d+)"', node["html"])
            eid = m.group(1) if m else None
            if eid is None and len(node["target"]) == 1 and isinstance(node["target"][0], str):
                eid = page.evaluate(ID_JS, node["target"][0])
            if eid in ("0", "1"):      # <html>/<head> => treat as page-level
                eid = None
            out.append(Issue(category=cat, rule=rule, wcag=AXE_WCAG.get(v["id"], v["id"]),
                             severity=SEV.get(node.get("impact") or v.get("impact"), "moderate"),
                             message=v["help"], html=STRIP_ID.sub("", node["html"])[:300], element_id=eid,
                             bbox=get_bbox(page, eid) if eid else None, source="axe"))
    return out


def merge(ours, axe):

    axe_keys = {(a.rule, a.element_id) for a in axe}

    for i in ours:
        if (i.rule, i.element_id) in axe_keys:
            i.meta["axe"] = True

    seen = {
        (i.rule, i.element_id)
        for i in ours
        if i.status == "fail"
    }

    extra = []

    for a in axe:
        key = (a.rule, a.element_id)

        if key not in seen:
            seen.add(key)
            extra.append(a)

    return extra