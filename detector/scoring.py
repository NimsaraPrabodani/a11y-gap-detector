WEIGHTS = {"contrast": 25, "images": 20, "forms": 20, "size": 15, "headings": 10, "other": 10}
SEV_ORDER = {"critical": 0, "serious": 1, "moderate": 2}


def grade(score: float) -> str:
    for cut, g in ((90, "A"), (80, "B"), (70, "C"), (60, "D")):
        if score >= cut:
            return g
    return "F"


def compute(checked: dict, issues: list):
    cats = {}
    for c, n in checked.items():
        fails = sum(1 for i in issues if i.category == c and i.status == "fail")
        total = max(n, fails)
        if total == 0:          # nothing to check -> left out
            continue
        cats[c] = round(100 * (total - fails) / total, 1)
    wsum = sum(WEIGHTS[c] for c in cats)
    overall = round(sum(WEIGHTS[c] * s for c, s in cats.items()) / wsum, 1) if wsum else 100.0
    return cats, overall, grade(overall)


def order(issues: list):
    issues.sort(key=lambda i: (i.status != "fail", SEV_ORDER[i.severity]))
    for n, i in enumerate(issues, 1):
        i.number = n
    return issues