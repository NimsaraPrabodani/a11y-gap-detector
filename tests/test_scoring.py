from detector.axe_runner import merge
from detector.schema import Issue
from detector.scoring import compute, grade, order


def mk(cat="contrast", rule="low-contrast", eid="5", status="fail", sev="serious", source="custom"):
    return Issue(category=cat, rule=rule, wcag="1.4.3", severity=sev, message="m",
                 element_id=eid, status=status, source=source)


def test_grade_boundaries():
    assert [grade(s) for s in (100, 90, 89.9, 80, 70, 60, 59.9)] == ["A", "A", "B", "B", "C", "D", "F"]


def test_review_items_do_not_reduce_score():
    cats, overall, g = compute({"contrast": 4}, [mk(status="review")])
    assert cats["contrast"] == 100.0 and g == "A"


def test_empty_categories_are_left_out_and_weights_renormalised():
    cats, overall, _ = compute({"contrast": 0, "images": 2}, [mk("images", "missing-alt")])
    assert "contrast" not in cats and overall == 50.0


def test_fails_never_exceed_total():
    cats, _, _ = compute({"images": 1}, [mk("images", "missing-alt", "1"), mk("images", "missing-alt", "2")])
    assert cats["images"] == 0.0


def test_order_puts_fails_first_then_severity():
    items = [mk(status="review", sev="critical"), mk(sev="moderate"), mk(sev="critical")]
    order(items)
    assert [(i.status, i.severity) for i in items] == [("fail", "critical"), ("fail", "moderate"), ("review", "critical")]
    assert [i.number for i in items] == [1, 2, 3]


def test_merge_only_returns_axe_only_findings_and_flags_overlap():
    ours = [mk(eid="5")]
    axe = [mk(eid="5", source="axe"), mk(eid="9", source="axe")]
    extra = merge(ours, axe)
    assert [a.element_id for a in extra] == ["9"] and ours[0].meta.get("axe") is True
