"""Reconciliation + data-integrity checks for finance datasets.

The single biggest source of manual finance effort is reconciling two
systems that should agree but do not (ERP vs payment processor, invoice
register vs GL). This module joins two record sets on a key and reports
matches, value mismatches, and one-sided records, plus a set of integrity
assertions that flag dirty data before it reaches a report.
"""
from __future__ import annotations

from decimal import Decimal


def reconcile(left: list[dict], right: list[dict], key: str, value: str,
              tolerance: float = 0.01) -> dict:
    """Reconcile two record sets on `key`, comparing `value`.

    Returns a dict with matched, mismatched, only_left, only_right.
    """
    tol = Decimal(str(tolerance))
    lmap = {r[key]: r for r in left}
    rmap = {r[key]: r for r in right}

    matched, mismatched = [], []
    for k in lmap.keys() & rmap.keys():
        lv = Decimal(str(lmap[k][value]))
        rv = Decimal(str(rmap[k][value]))
        diff = lv - rv
        if abs(diff) <= tol:
            matched.append({key: k, "value": lv})
        else:
            mismatched.append({key: k, "left": lv, "right": rv, "diff": diff})

    only_left = [lmap[k] for k in lmap.keys() - rmap.keys()]
    only_right = [rmap[k] for k in rmap.keys() - lmap.keys()]

    return {
        "matched": matched,
        "mismatched": mismatched,
        "only_left": only_left,
        "only_right": only_right,
        "summary": {
            "matched": len(matched),
            "mismatched": len(mismatched),
            "only_left": len(only_left),
            "only_right": len(only_right),
        },
    }


def integrity_report(records: list[dict], required: list[str],
                     numeric: list[str] | None = None,
                     unique: str | None = None) -> list[str]:
    """Return a list of human-readable integrity problems (empty == clean)."""
    problems: list[str] = []
    numeric = numeric or []

    for i, row in enumerate(records):
        for col in required:
            if row.get(col) in (None, "", "NaN"):
                problems.append(f"row {i}: missing required field '{col}'")
        for col in numeric:
            try:
                Decimal(str(row[col]))
            except Exception:
                problems.append(f"row {i}: non-numeric value in '{col}' -> {row.get(col)!r}")

    if unique:
        seen, dupes = set(), set()
        for row in records:
            v = row.get(unique)
            if v in seen:
                dupes.add(v)
            seen.add(v)
        for v in sorted(map(str, dupes)):
            problems.append(f"duplicate key in '{unique}': {v}")

    return problems
