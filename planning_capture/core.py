import json
from pathlib import Path

TYPES = ("sales_order", "work_order", "release", "line")
RULES = {
    "released_qualified": ("work_order", "release", "line"),
    "orders_covered": ("sales_order", "work_order"),
    "priority_due": ("sales_order", "work_order"),
}
FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
COVERAGE_NOTE = "Transitions reflect capture coverage, not planning performance."


def _str(v):
    return v if isinstance(v, str) and v else None


def scope(data):
    """Return (records by scoped type, horizon_end) from a capture dict or bare record list."""
    horizon = None
    records = data
    if isinstance(data, dict):
        horizon = data.get("horizon_end")
        records = data.get("records")
    by_type = {t: [] for t in TYPES}
    if isinstance(records, list):
        for r in records:
            if isinstance(r, dict) and isinstance(r.get("type"), str) and r["type"] in by_type:
                by_type[r["type"]].append(r)
    return by_type, horizon


def _verdict(rule, verdict, gaps=()):
    return {"rule": rule, "verdict": verdict, "gaps": list(gaps)}


def _released_qualified(b, _h):
    released = {s for r in b["release"] if (s := _str(r.get("sku")))}
    qualified = set()
    for ln in b["line"]:
        skus = ln.get("skus")
        if _str(ln.get("id")) and isinstance(skus, list):
            qualified.update(s for s in skus if _str(s))
    ok = all((s := _str(w.get("sku"))) and s in released and s in qualified for w in b["work_order"])
    return _verdict("released_qualified", "pass" if ok else "fail")


def _orders_covered(b, _h):
    covered = {s for w in b["work_order"] if (s := _str(w.get("so_id")))}
    ok = all((i := _str(o.get("id"))) and i in covered for o in b["sales_order"])
    return _verdict("orders_covered", "pass" if ok else "fail")


def _priority_due(b, horizon):
    if not isinstance(horizon, str):
        return _verdict("priority_due", "unknown", ["horizon_end"])
    covered = {s for w in b["work_order"] if (s := _str(w.get("so_id")))}
    failed = no_due = False
    for o in b["sales_order"]:
        p = o.get("priority")
        if isinstance(p, bool) or p not in (1, 2):
            continue
        oid = _str(o.get("id"))
        if not oid:
            failed = True
        elif oid in covered:
            due = o.get("due")
            if not isinstance(due, str):
                no_due = True
            elif due >= horizon:
                failed = True
    if failed:
        return _verdict("priority_due", "fail")
    if no_due:
        return _verdict("priority_due", "unknown", ["due"])
    return _verdict("priority_due", "pass")


_EVAL = {"released_qualified": _released_qualified, "orders_covered": _orders_covered,
         "priority_due": _priority_due}


def evaluate(data):
    by_type, horizon = scope(data)
    counts = {t: len(by_type[t]) for t in TYPES}
    verdicts = []
    for rule, needs in RULES.items():
        missing = [t for t in needs if not counts[t]]
        verdicts.append(_verdict(rule, "unknown", missing) if missing else _EVAL[rule](by_type, horizon))
    return {"counts": counts, "verdicts": verdicts}


def load(path):
    return json.loads(Path(path).read_text())


def baseline(path=None):
    return evaluate(load(path or FIXTURES / "scoped.json"))


def compare(scoped_path=None, unscoped_path=None):
    before = evaluate(load(unscoped_path or FIXTURES / "unscoped.json"))
    after = baseline(scoped_path)
    prev = {v["rule"]: v["verdict"] for v in before["verdicts"]}
    transitions = [
        {"rule": v["rule"], "from": prev[v["rule"]], "to": v["verdict"],
         "transition": f"{prev[v['rule']]}-to-{v['verdict']}"}
        for v in after["verdicts"] if v["verdict"] != prev[v["rule"]]
    ]
    passing = sum(v["verdict"] == "pass" for v in after["verdicts"])
    return {
        "transitions": transitions,
        "transitions_note": COVERAGE_NOTE,
        "target_attainment": {"passing": passing, "total": len(after["verdicts"])},
        "before": before,
        "after": after,
    }
