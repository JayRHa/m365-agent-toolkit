"""Small, deterministic operations over values explicitly supplied by a caller."""
import json
import re
from pathlib import Path
from decimal import Decimal
from collections import Counter

GROUPS = json.loads(Path(__file__).with_name("collection.json").read_text(encoding="utf-8"))
SKILLS = {s["id"]: s for group in GROUPS for s in group["skills"]}


def lookup(query: str) -> list[dict]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    if not terms:
        return []
    def score(skill):
        title = skill["title"].lower() + " " + skill["id"]
        text = title + " " + skill["description"].lower()
        return sum((3 if term in title else 1) for term in terms if term in text)
    ordered = sorted(SKILLS.values(), key=score, reverse=True)
    return [{"id": s["id"], "name": s["title"], "use": s["description"]} for s in ordered if score(s)][:5]


def gate(total: int, passed: int, failed: int, threshold: int = 95) -> dict:
    if any(type(x) is not int for x in (total, passed, failed, threshold)):
        raise ValueError("Use whole numbers")
    if total < 1 or min(passed, failed) < 0 or passed + failed > total or not 1 <= threshold <= 100:
        raise ValueError("Check counts and threshold")
    return {"eligible": total, "succeeded": passed, "failed": failed,
            "unreported": total-passed-failed, "success_percent": round(100*passed/total, 2),
            "minimum_successes": (total*threshold+99)//100,
            "threshold_met": 100*passed >= total*threshold,
            "note": "Numeric check only. An owner must verify the remaining criteria."}


def changes(before: list[str], after: list[str]) -> dict:
    """Compare direct assignments encoded as intent|target ID|filter mode|filter ID."""
    def rows(values):
        if len(values) > 2000:
            raise ValueError("Use at most 2,000 rows per snapshot")
        for value in values:
            if not re.fullmatch(r"(include|exclude)\|[a-zA-Z0-9._-]{1,128}\|(none\|-|(include|exclude)\|[a-zA-Z0-9._-]{1,128})", value):
                raise ValueError("Use include|target-id|none|- or exclude|target-id|include|filter-id")
        return set(values)
    a, b = rows(before), rows(after)
    return {"added": sorted(b-a), "removed": sorted(a-b), "unchanged": len(a & b),
            "duplicate_rows": len(before)+len(after)-len(a)-len(b),
            "effective_device_count": None}


def variance(previous: str, current: str) -> dict:
    if any(not re.fullmatch(r"-?\d{1,14}(?:\.\d{1,6})?", x) for x in (previous, current)):
        raise ValueError("Supply finite decimal amounts in the same currency using a decimal point")
    first, last = Decimal(previous), Decimal(current)
    delta = last-first
    return {"delta": format(delta, "f"),
            "percent": format(100*delta/first, ".2f") if first > 0 else None,
            "basis": "Percent is only defined here for a positive baseline."}


def action_register(lines: list[str]) -> dict:
    """Group already labeled notes. Never infer ownership or dates."""
    rows = []
    if len(lines) > 200:
        raise ValueError("Use up to 200 lines")
    for i, line in enumerate(lines, start=1):
        if len(line) > 500:
            raise ValueError("Use short redacted lines")
        fields = [part.strip() for part in line.split("|")]
        if len(fields) != 4 or fields[0] not in ("decision","action","question") or not fields[1]:
            raise ValueError("Use type|summary|owner|date and leave unknown fields empty")
        kind, summary, owner, due = fields
        rows.append({"line": i, "type": kind, "summary": summary, "owner": owner or None, "date": due or None})
    return {"rows": rows, "counts": dict(Counter(r["type"] for r in rows)),
            "incomplete_actions": [r["line"] for r in rows if r["type"] == "action" and (not r["owner"] or not r["date"])]}
