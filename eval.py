import json, sys
from pathlib import Path
from detector.pipeline import scan


def match(truth, issues):
    used = set()
    for t in truth:
        for k, i in enumerate(issues):
            if k in used or i.status != "fail" or i.rule != t["rule"]:
                continue
            ok = (i.element_id is None) if t["needle"] is None else (t["needle"] in i.html)
            if ok:
                used.add(k)
                break
    return used


def seeded(dir_="tests/pages"):
    rows = []
    for page in sorted(Path(dir_).glob("seeded*.html")):
        truth = json.loads(page.with_suffix(".truth.json").read_text())
        res = scan(str(page), use_ai="--ai" in sys.argv)
        used = match(truth, res.issues)
        fails = [i for i in res.issues if i.status == "fail"]
        extra = [i for k, i in enumerate(res.issues) if k not in used and i.status == "fail"]
        fixes = [i for i in fails if i.fix_status in ("verified", "unverified")]
        rows.append(dict(page=page.name, planted=len(truth), recall=len(used) / len(truth),
                         reported=len(fails), unmatched=len(extra), score=res.overall,
                         fix_ok=sum(i.fix_status == "verified" for i in fixes), fix_total=len(fixes)))
        print(page.name, "unmatched (check by hand):", [(i.rule, i.html[:60]) for i in extra])
    return rows


def real(urls):
    for u in urls:
        res = scan(u)
        axe_only = sum(i.source == "axe" for i in res.issues)
        overlap = sum(bool(i.meta.get("axe")) for i in res.issues)
        agree = overlap / (overlap + axe_only) if overlap + axe_only else 1.0
        print(u, f"score={res.overall} overlap={overlap} axe_only={axe_only} agreement={agree:.0%}")


if __name__ == "__main__":
    rows = seeded()
    for r in rows:
        print(r)
    by_planted = sorted(rows, key=lambda r: -r["planted"])
    print("score ordering correct:", all(a["score"] <= b["score"] for a, b in zip(by_planted, by_planted[1:])))
    # real([... your 5 public URLs ...])