from dataclasses import dataclass, field


@dataclass
class Issue:
    category: str          # contrast | images | forms | size | headings | other
    rule: str              # e.g. low-contrast, missing-alt
    wcag: str              # e.g. "1.4.3"
    severity: str          # critical | serious | moderate
    message: str
    html: str = ""
    element_id: str | None = None   # None = page-level issue
    bbox: dict | None = None
    status: str = "fail"            # fail | review (needs manual review)
    source: str = "custom"          # custom | axe
    number: int = 0
    explanation: str = ""           # filled by AI layer
    fix: str = ""
    fix_status: str = "none"        # none | verified | unverified
    meta: dict = field(default_factory=dict)
