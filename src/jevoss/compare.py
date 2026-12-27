"""Paired comparison of two runs on the same items, with bootstrap intervals.

Runs are decision-record files (JSONL, one decision per line) written by the eval jobs.
"""

from __future__ import annotations

import json

from .metrics import Decision, accuracy, brier, ece, nll, paired_difference


def load(path: str) -> list[Decision]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                d = json.loads(line)
                d["values"], d["probs"] = tuple(d["values"]), tuple(d["probs"])
                d["gold_dist"] = tuple(d["gold_dist"]) if d.get("gold_dist") else None
                d["tags"] = tuple(d.get("tags", ()))
                out.append(Decision(**d))
    return out


def dump(path: str, decisions: list[Decision]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        fh.writelines(json.dumps(d.__dict__, ensure_ascii=False) + "\n" for d in decisions)


def _validate_pairs(a: list[Decision], b: list[Decision]) -> int:
    """Check pairs in paired_difference order and count distinct shared keys."""
    left = {(d.item, d.field): d for d in a}
    shared = set()
    for right in b:
        key = (right.item, right.field)
        match = left.get(key)
        if match is None:
            continue
        fields = [name for name in ("kind", "lang", "gold") if getattr(match, name) != getattr(right, name)]
        if set(match.values) != set(right.values):
            fields.append("values")
        if fields:
            raise ValueError(f"Incompatible decisions for {key!r} (different {', '.join(fields)}).")
        shared.add(key)
    if not shared:
        raise ValueError("The two files share no decisions in common (no matching (item, field) pairs).")
    return len(shared)


def compare(a: list[Decision], b: list[Decision], n: int = 2000, seed: int = 0) -> dict:
    """Difference b - a for each metric (negative Brier/NLL/ECE = b is better)."""
    paired = _validate_pairs(a, b)
    out = {"samples": n, "seed": seed}
    for name, fn in (("accuracy", accuracy), ("brier", brier), ("nll", nll), ("ece", ece)):
        point, (lo, hi) = paired_difference(a, b, fn, n=n, seed=seed)
        out[name] = {"diff": round(point, 4), "ci95": [round(lo, 4), round(hi, 4)], "significant": lo > 0 or hi < 0}
    out["paired_decisions"] = paired
    return out
